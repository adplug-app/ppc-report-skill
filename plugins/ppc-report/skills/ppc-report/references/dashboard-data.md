# The dashboard's data

Write `report.json` with the fields below, then run `python3 scripts/build_dashboard.py report.json client-report.html`. [assets/example-report.json](../assets/example-report.json) is a small, made-up one with every kind of field in it. Copy its shape, never its numbers.

**Write one short Python script that reads the files and makes `report.json`.** Don't copy rows across by hand: there are hundreds of them, and one wrong digit is hard to find. Write only the text, the verdicts and the reasons yourself.

Plain numbers only: `10350`, not `"$10,350"`. **Never add totals, rates or percentages:** the page works them out.

## The report needs these

| Field | What goes in |
|---|---|
| `label` | `""` for a real client. If the files say they're example, sample or test data, write "Example data, not a client account", so nobody takes the numbers for real ones. |
| `client` | The client's name. |
| `period` | `name`, `short`, `start` (YYYY-MM-DD), `days`. Add `mark` (`from` and `to`, days of the month such as 26 and 29, and `name`) to shade a holiday on the daily chart, or leave it out. |
| `before` | The same for the month you compare with, without `mark`. |
| `sameMonthLastYear` | `name`, `spend`, `leads`, `qualified`, or `null`. |
| `pulled`, `timeZone` | When the data was taken, and in which time zone. If the accounts have different ones, name each: "New York (Google), UTC (LinkedIn)". |
| `currency` | `code` and `symbol`. One currency for everything. |
| `result` | `one` and `many` ("lead", "leads"), and `countedIn` ("Acme's CRM"): where the client counts them. If you have no count from the client, write "the client's CRM". For a shop: "sale", "sales", "the shop". |
| `targets` | `leads`, `costPerLead`, `qualified`. For a shop, `leads` is orders and `costPerLead` is cost per order. |
| `channels` | One per platform: `id`, `name`, `counts` (what it counts as a conversion), `budget`, `crm` and `crmBefore` (`leads`, `qualified`, and `revenue` for a shop: the client's own count). Ids with a logo: `google`, `microsoft`, `meta`, `linkedin`, `reddit`. |
| `campaigns` | One per campaign: `channel`, `name`, `now` and `before` (`spend`, `impressions`, `clicks`, `conversions`, and `frequency` for Meta), `verdict`, `reason`. Use `null` for a month it didn't run. |
| `daily` | `now` and `before`, each with one entry per channel id: `spend`, `impressions`, `clicks`, `conversions`, `leads` and `qualified` (the client's count), one number per day of the month, with 0 for a day with no ads. Use `[]` for a list you don't have. Never put platform conversions in `leads`. |
| `text` | `summary`, `findings` (`title`, `body`), `next` (`what`, `who`, `by`), `ask`, `note`, `season`. |

## Fill these in too, whenever the files have the data

Each one switches on a part of the dashboard. Without it, that part isn't drawn. Start with the ads: they get their own section on the Google, Meta and LinkedIn pages.

| Field | What goes in | What it adds |
|---|---|---|
| `reports` | The rows for each channel's own reports: search terms, devices, ads, age groups and more. [channel-reports.md](channel-reports.md) lists all of them. | Most of each channel's page |
| `months` | `names`: up to 24 months, oldest first, as "2026-11". Start with the first month that had ads. Then one entry per channel id with `spend`, `impressions`, `clicks`, `conversions`, `leads`, `qualified` and `budget`: one number per month, `null` for a month with no ads. The last month is the month of the report. | The trend by month, and the last 3 and 12 months |
| `campaigns[].short` | A name the client can read: "Google non-brand search", not "Search \| Non-brand \| EN". Start with the platform. | Readable tables |
| `campaigns[].type` | "Search, non-brand", "Search, brand", "Search, competitors", "Performance Max", "Retargeting", "Lead gen" and so on. | Spend by campaign type |
| `campaigns[].line` | Under 12 words on what happened to it: "The same 107 conversions as October, for $1,200 more." | The line under its name |
| `campaigns[].budget`, `daily` | Its budget for the month, and its spend for each day of the month. | Pacing by campaign |
| `campaigns[].startDay` | The day of the month it started, if it started part way through. | A fair pace for it |
| `campaigns[].crm`, `crmBefore` | `leads` and `qualified`: the client's own count for this campaign. | Leads and cost per lead by campaign |
| `campaigns[].searchShare`, `searchShareBefore` | Google and Microsoft search only: `won`, `lostToBudget`, `lostToRank` in whole percents. Leave out if any value is capped or blank. | Search impression share |
| `changes` | Up to 5, the biggest first: `{"campaign": "<short name>", "metric": "cpc"}` or `{"channel": "microsoft", "metric": "qualified"}`. Metrics: `spend`, `clicks`, `ctr`, `cpc`, `conversions`, `costPerConversion`, `conversionRate`, `frequency`, `leads`, `costPerLead`, `qualified`, `costPerQualified`. | "What changed" (without it, the page picks) |
| `move` | `from` and `to` (short names) and `amount`, if one of your next steps moves budget. | Where the budget slider starts |
| `notes` | The short version of the text, for the Notes page: `happened` (3 short sentences in one string), `why` (up to 3: `channel`, `title`, `body` under 20 words), `next` (`what`, `who`, `by`), `ask`, `askTitle` ("To approve", or "We need from you" when the ask is to send something), `askBy` (a date), `askWhy` (one sentence), `counting` (how leads are counted), `missing` (what isn't in the report and why: a platform with no ads that month or that couldn't be read, a month with ads for only part of it). When `notes` is there, the Notes page shows it and not `text`, so anything the client has to know goes in here. | A Notes page that's quick to read |
| `period.asOf` | The last day with data, only when the month isn't over. | Pacing to that day |

The client's own count may come as a CRM export with one row per lead. Count the rows by day, by campaign and by month, and count the qualified ones the same way.

## Verdicts

- `keep`: on target and doing its job.
- `fix`: costing the client money, and you know what to do about it.
- `watch`: moving the wrong way, or the count can't be trusted yet.
- `early`: too few conversions to judge.

Give each one a reason under 25 words with a number in it.

## If something is missing

- Ads that started part way through the month before: say the date in the summary. A change against part of a month isn't a rise, so don't call it one.
- No count from the client: set `leads` to `null` in every `crm`. Never put the platforms' numbers there. The dashboard then shows each platform on its own, and the count is your one ask.
- A count for only some platforms, or one total with no split: also set `leads` to `null` in every `crm`, or one platform's spend lands on another's leads. Give the count you have in the summary, and ask for the split by platform.
- No qualified leads, or a shop: set `qualified` to `null` everywhere.
- No budget: set it to `null`, and the budget charts disappear.
- A campaign that ran only last month: keep it with `"now": null`, or last month's totals come out too low.
- More than 30 campaigns: keep the ones that spent the most and add one row per channel called "Other campaigns", so spend still adds up.
