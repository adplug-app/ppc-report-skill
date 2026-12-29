# Reading exports

Ask for one file per platform: **campaigns by day, for this month and the month before**. Column names change with the language, the account and the view, so match them by meaning. If two columns could fit, ask.

Then ask for one more file with a single row per campaign per month: search impression share and both "lost" columns for Google and Microsoft, reach and frequency for Meta. None of these can be added up or averaged from daily rows.

These two files are enough for a report. Everything else makes each channel's page fuller, so use whatever they send: search terms, keywords, ads, devices, locations, hours, placements, age and gender, demographics, and the monthly totals for the last year or two. [channel-reports.md](channel-reports.md) says where each one goes. One file can hold many reports: look for a column that names the report, and go through every value in it.

| You need | Usually called |
|---|---|
| Date | Day, Date, Start Date, Gregorian date |
| Campaign | Campaign, Campaign name (LinkedIn may call this level Campaign group) |
| Spend | Cost, Spend, Amount spent, Total spent |
| Impressions | Impr., Impressions |
| Clicks | Clicks, Link clicks |
| Conversions | Conversions, Results, Leads |

## Ads and assets

To show how each ad did, ask for these too, for the report month:

| Platform | Export |
|---|---|
| Google Ads | **Ads**, with the headline, description, path and ad strength columns. **Assets**, once for headlines and descriptions and once for sitelinks, callouts and the rest, with the segment "This asset vs. Other" on the second one. For Performance Max: **asset groups**, and the assets in them. |
| Meta Ads | **Ads**, with body, title, call to action, frequency, link clicks, 3-second video plays and video plays at 100%. For ads that mix several pictures or texts, the same with a breakdown by image or video, text, headline and call to action. |
| LinkedIn Ads | **Ad performance report**, with the intro text, headline, format, engagement, leads, lead form opens and video completions. |
| Microsoft Ads, Reddit Ads | **Ads**, with the usual columns. |

If an export has the numbers and not the words, show the ad with its name and format. Don't make the words up.

## Traps

- **Title lines and total rows.** Google Ads puts lines above the header, and many files end with total rows. Drop both, or spend counts twice.
- **Numbers as text.** "1,234.50", "$1,234", "1.234,50", "--" and "< 10%". Convert them before adding up, and treat "--" as missing, not zero.
- **Currency.** Never add two currencies. Convert with a rate and a date the user gives you, and write both in the notes.
- **Google "All conv."** also counts secondary actions and people who only saw an ad. Use "Conversions", the same column for both months.
- **Meta "Results"** can mean something different for each campaign: leads for one, link clicks for the next. Check the result type and only use the one that matches the client's lead or sale.
- **Assets don't add up.** One click counts for every headline and sitelink that was showing. With "This asset vs. Other", each asset has two rows with the same impressions: count the impressions once, and keep the two kinds of clicks apart.
- **Meta clicks.** "Clicks (all)" includes likes and profile taps. "Link clicks" doesn't. Use one for both months and name it.
- **Frequency doesn't add up.** It's impressions divided by reach, and one person can be reached on many days. Use the monthly file.
- **LinkedIn** can have both leads (from its forms) and conversions (on the website). Pick the one that matches, or show them separately.
- **Time zones.** LinkedIn reports in UTC and the others usually use the account's own time zone, so the first and last day of the month won't line up exactly. Say so in the notes.
- **Missing days** are normal for paused campaigns. Missing campaigns aren't: ask if the export was filtered.

Before you go on, tell the user in one line per file: the dates, how many campaigns, and total spend. It's the quickest way for them to spot a wrong export.
