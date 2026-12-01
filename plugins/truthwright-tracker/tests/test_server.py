"""Unit and protocol tests for the Truthwright MCP server (stdlib unittest)."""
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SERVER = ROOT / "mcp" / "truthwright_server.py"
sys.path.insert(0, str(SERVER.parent))

import truthwright_server as cf  # noqa: E402

JD = """Senior Machine Learning Engineer. 5+ years of experience with Python, PyTorch and
machine learning in production. Build retrieval augmented generation pipelines with a vector
database. Deploy on AWS with Docker and Kubernetes. Python and SQL are essential. Experience
with MLOps, Kubernetes and LLM evaluation preferred."""

RESUME = """# Jane Doe
Machine learning engineer with 6 years of Python, PyTorch and SQL. Built retrieval augmented
generation systems on a vector database; deployed services on AWS with Docker."""


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        os.environ["TRUTHWRIGHT_HOME"] = self.tmp.name
        os.environ["TRUTHWRIGHT_TODAY"] = "2026-12-01"
        self.server = cf.Server(cf.Store(Path(self.tmp.name)))

    def tearDown(self):
        self.server.store.db.close()
        self.tmp.cleanup()
        os.environ.pop("TRUTHWRIGHT_TODAY", None)

    def call(self, name, **args):
        resp = self.server.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                                   "params": {"name": name, "arguments": args}})
        result = resp["result"]
        text = result["content"][0]["text"]
        if result["isError"]:
            raise AssertionError(text)
        return json.loads(text)

    def call_err(self, name, **args):
        resp = self.server.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                                   "params": {"name": name, "arguments": args}})
        self.assertTrue(resp["result"]["isError"])
        return resp["result"]["content"][0]["text"]


class TestProtocol(Base):
    def test_initialize_and_list(self):
        init = self.server.handle({"jsonrpc": "2.0", "id": 0, "method": "initialize",
                                   "params": {"protocolVersion": "2025-06-18"}})
        self.assertEqual(init["result"]["protocolVersion"], "2025-06-18")
        self.assertIsNone(self.server.handle({"jsonrpc": "2.0", "method": "notifications/initialized"}))
        tools = self.server.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})["result"]["tools"]
        self.assertEqual({t["name"] for t in tools}, set(cf.TOOLS))
        for t in tools:
            self.assertEqual(t["inputSchema"]["type"], "object")

    def test_unknown_protocol_falls_back(self):
        init = self.server.handle({"jsonrpc": "2.0", "id": 0, "method": "initialize",
                                   "params": {"protocolVersion": "1999-01-01"}})
        self.assertIn(init["result"]["protocolVersion"], cf.SUPPORTED_PROTOCOLS)

    def test_unknown_method(self):
        resp = self.server.handle({"jsonrpc": "2.0", "id": 3, "method": "nope"})
        self.assertEqual(resp["error"]["code"], -32601)

    def test_stdio_subprocess(self):
        msgs = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
             "params": {"name": "pipeline_stats", "arguments": {}}},
            "not json",
        ]
        payload = "\n".join(m if isinstance(m, str) else json.dumps(m) for m in msgs) + "\n"
        proc = subprocess.run([sys.executable, str(SERVER)], input=payload, capture_output=True,
                              text=True, timeout=20, env={**os.environ})
        lines = [json.loads(l) for l in proc.stdout.splitlines() if l.strip()]
        self.assertEqual(len(lines), 3)
        self.assertEqual(lines[0]["result"]["serverInfo"]["name"], "truthwright")
        self.assertFalse(lines[1]["result"]["isError"])
        self.assertEqual(lines[2]["error"]["code"], -32700)


class TestProfile(Base):
    def test_incomplete_then_complete(self):
        p = self.call("profile_get")
        self.assertFalse(p["complete"])
        self.assertIn("master_resume", p["missing"])
        p = self.call("profile_save", profile={
            "name": "Jane", "target_titles": ["ML Engineer"], "locations": ["Remote"],
            "years_experience": 6, "core_skills": ["Python"]}, master_resume_markdown=RESUME)
        self.assertTrue(p["complete"], p["missing"])
        p = self.call("profile_save", profile={"locations": None})
        self.assertIn("locations", p["missing"])


class TestJobs(Base):
    def add(self, **kw):
        base = {"company": "Acme Pvt Ltd", "title": "ML Engineer", "location": "Bengaluru",
                "url": "https://www.acme.com/jobs/1?utm_source=x", "score": 82}
        base.update(kw)
        return self.call("job_upsert", **base)

    def test_dedupe_by_company_title_location(self):
        first = self.add()
        self.assertTrue(first["created"])
        again = self.add(company="ACME", url="https://other.example/123", score=90)
        self.assertFalse(again["created"])
        self.assertEqual(again["duplicate_of"], first["job"]["id"])
        self.assertEqual(again["job"]["score"], 90)

    def test_dedupe_by_url(self):
        first = self.add()
        again = self.call("job_upsert", company="Acme", title="Machine Learning Engineer II",
                          location="Bangalore", url="http://acme.com/jobs/1/")
        self.assertFalse(again["created"])
        self.assertEqual(again["duplicate_of"], first["job"]["id"])

    def test_score_bounds(self):
        self.assertIn("0-100", self.call_err("job_upsert", company="A", title="B", score=150))

    def test_status_flow_and_followups(self):
        jid = self.add()["job"]["id"]
        self.assertIn("Cannot move", self.call_err("job_update", id=jid, status="offer"))
        job = self.call("job_update", id=jid, status="applied")
        self.assertEqual(job["applied_at"], "2026-12-01")
        self.assertEqual(job["follow_up_at"], "2026-12-08")
        self.assertEqual(self.call("followups_due")["count"], 0)
        self.assertEqual(self.call("followups_due", days_ahead=7)["count"], 1)
        job = self.call("job_update", id=jid, status="rejected", notes_append="Auto-reject email")
        self.assertEqual(job["follow_up_at"], "")
        self.assertIn("[2026-12-01] Auto-reject email", job["notes"])
        hist = self.call("job_get", id=jid)["history"]
        self.assertEqual([h["kind"] for h in hist].count("status"), 2)

    def test_force_override(self):
        jid = self.add()["job"]["id"]
        self.assertEqual(self.call("job_update", id=jid, status="offer", force=True)["status"], "offer")

    def test_list_filters_and_stats(self):
        self.add()
        self.add(company="Beta", score=55, url="https://beta.io/j/2")
        self.add(company="Gamma", score=None, url="https://gamma.io/j/3")
        self.assertEqual(self.call("job_list", min_score=80)["count"], 1)
        self.assertEqual(self.call("job_list", query="Beta")["count"], 1)
        self.assertEqual(self.call("job_list", status=["new"])["count"], 3)
        self.assertIn("Unknown status", self.call_err("job_list", status="bogus"))
        stats = self.call("pipeline_stats")
        self.assertEqual(stats["by_status"]["new"], 3)
        self.assertIsNone(stats["response_rate_pct"])

    def test_export_csv_confined(self):
        self.add()
        out = self.call("export_csv", filename="mine")
        self.assertTrue(out["path"].endswith("mine.csv"))
        self.assertEqual(out["rows"], 1)
        self.assertIn("plain file name", self.call_err("export_csv", filename="../evil.csv"))


class TestAts(Base):
    def test_terms_and_coverage(self):
        terms = cf.extract_terms(JD)
        self.assertIn("machine learning", terms)
        self.assertIn("retrieval augmented generation", terms)
        self.assertIn("kubernetes", terms)
        res = cf.ats_match(JD, RESUME)
        self.assertIn("kubernetes", res["missing"])
        self.assertIn("python", res["matched"])
        self.assertIn(5, res["years_mentioned"])
        self.assertTrue(0 < res["coverage_pct"] < 100)

    def test_tool_uses_master_resume(self):
        self.assertIn("No resume_text", self.call_err("ats_match", job_description=JD))
        self.call("profile_save", master_resume_markdown=RESUME)
        self.assertGreater(self.call("ats_match", job_description=JD)["coverage_pct"], 0)

    def test_locations_excluded(self):
        self.call("profile_save", profile={"locations": ["Bengaluru, India"]}, master_resume_markdown=RESUME)
        jd = "AI Engineer, Bengaluru (hybrid). Python, Python, Kubernetes, Kubernetes in Bengaluru."
        res = self.call("ats_match", job_description=jd)
        self.assertNotIn("bengaluru", res["matched"] + res["missing"])
        self.assertIn("kubernetes", res["missing"])

    def test_symbols_terms(self):
        res = cf.ats_match("Strong C++ and C# needed. C++ daily. CI/CD pipelines, CI/CD.", "I write C# and CI/CD")
        self.assertIn("c#", res["matched"])
        self.assertIn("c++", res["missing"])


if __name__ == "__main__":
    unittest.main()
