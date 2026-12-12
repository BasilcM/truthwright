# Job sources

Use only authorized access. Report what you could not reach; never work around a block, sign-in wall or rate limit.

| Source | How | Notes |
|---|---|---|
| Job-board apps / connectors (e.g. Indeed) | The connector's own tools, when the user has connected it | Preferred: authorized, structured, includes posting dates |
| Employer career pages and applicant-tracking boards (Greenhouse, Lever, Ashby, Workday, SmartRecruiters) | Web search restricted to that board, plus title and location; then open the individual public posting | Freshest and most reliable; use the employer's page as the apply page |
| Regional boards: India (Naukri, Instahyre, Hirist, Foundit, Wellfound), EU (StepStone, Xing, Welcome to the Jungle, Arbeitnow), UK/IE (Reed, IrishJobs), AU/NZ (SEEK), US (Dice, Built In), remote (We Work Remotely, Remote OK) | Their official app or connector if the user has one; otherwise only public postings that web search returns | Do not crawl their search pages |
| LinkedIn and other sign-in sites | Only postings that appear in web search results as public pages; otherwise tell the user what to search for there | Never sign in, automate a browser or scrape |

## Freshness signals
`datePosted` in a posting's structured data · "Posted X hours/days ago" · "Reposted" (treat as older).

## Search query patterns
- `"<title>" "<city>" jobs posted this week`
- `"<title>" "<country>"` restricted to an applicant-tracking board such as Greenhouse
- `"<title>" remote "<country>" "visa sponsorship"` (only if the user needs sponsorship)
