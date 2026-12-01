# Privacy policy

Truthwright is open-source software that runs inside your own AI app. It has no servers of its own, no accounts and no telemetry. The author receives none of your data.

## What Truthwright handles
Your resume, your job-search preferences (titles, locations, experience, work authorization, notice period, optional salary expectation) and the jobs you track.

## Where it is stored
- **With the optional Truthwright Tracker:** in `~/.truthwright/` on your computer (`profile.json`, `master_resume.md`, `tracker.db`, and any CSV exports you create). Change the location with `TRUTHWRIGHT_HOME`.
- **Without the tracker:** in a `truthwright/` folder in the working folder you choose (`profile.json`, `master_resume.md`, `tracker.csv`), or only in your conversation if your app has no file access.

## What leaves your computer
Only what your AI app needs to do the task you asked for, under that app's own privacy terms: for example, search queries for job titles and locations, job pages it opens, and any connectors you have enabled. Truthwright never submits applications, sends messages or creates accounts for you.

## What is never stored
Government ID numbers, bank or card details and passwords. Setup removes them from a resume before saving it.

## Retention and deletion
Data stays until you delete it. Delete the `truthwright/` folder or `~/.truthwright/` to remove everything. Uninstalling the plugin does not delete your files.

## Children
Truthwright is not intended for people under 18.

## Contact
Questions: open an issue at https://github.com/BasilcM/truthwright/issues
