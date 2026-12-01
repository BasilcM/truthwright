# Job sources

Use what the user has; report what you could not reach. Prefer sources that show a posting date.

| Source | How | Good for | Notes |
|---|---|---|---|
| Job-board connectors (Indeed, etc.) | MCP connector tools | Structured results with dates | Best first choice when connected |
| Company career pages / ATS boards | Web search `site:boards.greenhouse.io`, `site:jobs.lever.co`, `site:jobs.ashbyhq.com`, `site:myworkdayjobs.com`, `site:smartrecruiters.com` + title + location | Freshest, direct apply | Dates often in page JSON-LD (`datePosted`) |
| LinkedIn | Web search `site:linkedin.com/jobs/view` + title + location; browser if the user is signed in | Volume | Many listings are reposts; verify on the company site when possible |
| Regional boards | India: Naukri, Instahyre, Hirist, Foundit, Wellfound · EU: StepStone, Xing, Welcome to the Jungle, Arbeitnow · UK/IE: Reed, IrishJobs · AU/NZ: SEEK · US: Dice, Built In, Wellfound · Remote: We Work Remotely, Remote OK | Local coverage | Choose by the profile's locations |
| Google Jobs aggregation | Web search with "jobs" + title + location + "past 24 hours"/"this week" | Discovery | Follow through to the original posting |

## Freshness signals
`datePosted` in JSON-LD · "Posted X hours/days ago" · URL IDs increasing over time · "Reposted" (treat as older).

## Search query patterns
- `"<title>" "<city>" jobs posted this week`
- `site:boards.greenhouse.io "<title>" <country>`
- `"<title>" remote "<country>" "visa sponsorship"` (only if the user needs sponsorship)
