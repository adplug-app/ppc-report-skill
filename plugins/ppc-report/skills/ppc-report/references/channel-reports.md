# The reports on each channel's page

Every channel gets its own page in the dashboard. Put the rows in `report.json` under `reports`, by channel and report id. The script adds the title, the columns, the notes and the order from `assets/report-blocks.json`.

**Fill in every report you have data for, and leave out the rest.** A missing report isn't drawn and nothing else breaks. The script then lists what's missing and which export would add it, so you can tell the user. Skip the ones that don't fit the account, such as Performance Max when there's no such campaign.

```json
"reports": {
  "google": {
    "actions": [{"name": "Quote form", "conversions": 128}],
    "terms": [{"name": "workplace safety training", "campaign": "Google non-brand search", "status": "Added", "spend": 1139, "impressions": 2595, "clicks": 156, "conversions": 14}],
    "hours": {"clicks": [[0, 1, "24 numbers, midnight first"], "7 lists, Monday first"], "conversions": ["the same shape"]}
  },
  "linkedin": {
    "who": {"tabs": [{"name": "Seniority", "rows": [{"name": "Director", "spend": 4210, "impressions": 61000, "clicks": 290, "conversions": 21}]}]}
  }
}
```

- Every row has a `name`. "Numbers" below means `spend`, `impressions`, `clicks` and `conversions`. Give all four when the export has them.
- `campaign` is the campaign's `short` name, the same as in `campaigns`.
- Use `null` for a value the platform hides, and `0` only when it really was zero.
- To add a note under a report, write `{"rows": [...], "note": "One sentence."}` instead of the list. Only for something the client needs to know to read it.
- Keep the 25 or so rows that spent the most in a long table, or were shown the most if there's no spend. Take them as they are: never scale the rows up to match the total.

## Ads and assets

This is the section right after the trend on the Google, Meta and LinkedIn pages. It shows which ads, and which parts of them, brought the results, and which ones to replace. **It's near the top of the page, so always fill in `ads` for these three.** The other reports in it depend on what the account has.

Each row in `ads` draws the ad next to its numbers:

```json
{"name": "Before and after", "campaign": "Meta whitening offer", "format": "Image", "text": "Two visits, no gel to sleep in.", "headline": "Whiter teeth by summer", "button": "Book now",
 "spend": 1080, "impressions": 86000, "clicks": 690, "conversions": 24, "frequency": 4.2, "verdict": "fix", "line": "Seen 4.2 times each. Fewer people click it."}
```

- **The ad's own words, exactly.** Google: `headlines` (the 3 shown most), `descriptions` (2) and `address` ("acme.com › courses"). Meta and LinkedIn: `text`, `headline`, `button` and `format` ("Image", "Video", "Carousel", "Document"). Leave out a part you don't have. Never write one yourself.
- `from` is the page or person the ad runs as, when it isn't the client.
- `image` is optional: the picture itself, small (about 400 pixels wide), as `data:image/jpeg;base64,...`. Never a web address: Meta's and LinkedIn's picture addresses stop working after a while. Without it, the dashboard draws the format.
- `verdict` is `keep`, `fix` (the client sees "Replace"), `watch` or `early`, and `line` says why, under 12 words with a number in it. Section 4 of [ppc-rules.md](ppc-rules.md) says when there's enough to judge. Leave both out if you can't tell.
- Take the ads that spent the most, up to 25.

**Rows in `lines`, `extras` and `groupassets` don't add up to the total, and you never add them.** The same click counts again for every headline, description and sitelink that was showing. The page already says so under each table.

## Google Ads (`google`)

| Id | What it shows | Each row | Where it comes from |
|---|---|---|---|
| `types` | Spend by campaign type | nothing to add | `type` on each campaign |
| `actions` | What Google counted as a conversion | `conversions` | Campaigns, split by conversion action |
| `pmax` | Where Performance Max spent its money: brand searches, other searches, YouTube, Display | numbers | Performance Max channel report and its search terms |
| `share` | Search impression share, and what was lost to budget and rank | nothing to add | `searchShare` on each search campaign |
| `terms` | Search terms | `campaign`, `status` ("Added", "Not added" or "Excluded"), numbers | Search terms report |
| `keywords` | Keywords and Quality Score | `campaign`, `match`, `quality` (1 to 10), `expectedCtr`, `adRelevance`, `landingPage`, numbers | Keywords, with the Quality Score columns |
| `scores` | Spend by Quality Score | nothing to add | worked out from `keywords` |
| `devices` | Devices | numbers | Campaigns, split by device |
| `ads` | Search ads, drawn | see "Ads and assets", with `strength` | Ads, with ad strength |
| `lines` | Headlines and descriptions | `tabs`: Headlines, Descriptions. Each with `campaign`, `impressions`, `clicks`, `conversions` | Ad assets report |
| `extras` | Sitelinks, callouts and other assets | `tabs`: Sitelinks, Callouts, Structured snippets, Calls, Images, whichever the account has. Each with `impressions`, `ownClicks` (on the asset itself), `adClicks` (on the rest of the ad while it was showing), `conversions`. Leave out `ownClicks` for callouts and snippets: nobody can click them | Assets report, split by "This asset vs. Other" |
| `groups` | Performance Max asset groups | `strength`, numbers | Asset groups |
| `groupassets` | Performance Max assets | `tabs`: Headlines, Descriptions, Images, Videos. Each with `group`, `impressions`, `clicks`, `conversions` | Assets inside the asset groups |
| `hours` | Hour by day | `clicks` and `conversions`, each 7 lists of 24 numbers, Monday first | Ad schedule: day and hour |
| `places` | Places | numbers | Locations |

## Microsoft Ads (`microsoft`)

| Id | What it shows | Each row | Where it comes from |
|---|---|---|---|
| `share` | Search impression share | nothing to add | `searchShare` on each search campaign |
| `rivals` | Share of voice against rivals. The client is the first row | `impressionShare`, `overlap`, `above`, `topOfPage`, `outranking`, in whole percents | Auction insights, or share of voice |
| `network` | Microsoft's own sites and search partners | numbers | Campaigns, split by network |
| `devices` | Devices | numbers | Campaigns, split by device |
| `profile` | LinkedIn profile data | `tabs`: Industry, Job function, Company. Each with `impressions`, `clicks`, `conversions` | Professional demographics report |
| `terms` | Search terms | `campaign`, numbers | Search terms report |
| `keywords` | Keywords and Quality Score | `campaign`, `match`, `quality`, numbers | Keyword report |
| `ads` | Ads, in a plain table | `campaign`, numbers | Ads |

## Meta Ads (`meta`)

| Id | What it shows | Each row | Where it comes from |
|---|---|---|---|
| `ads` | Ads, drawn | see "Ads and assets", with `frequency`. For videos, `views3` (3-second plays) and `viewsAll` (plays to the end) | Ads |
| `parts` | The same ads by picture or video, primary text, headline and button | `tabs`: Picture or video, Primary text, Headline, Button. Each with numbers | Ads, with a breakdown by each of them. Meta gives it only for ads that mix several |
| `tired` | How often people see one campaign's ads each week, and how many click | `name` (the day the week starts, "6 Oct"), `frequency`, `impressions`, `clicks`. Oldest first, 8 weeks if you have them | One campaign by week. Pick the one whose frequency rose the most |
| `placements` | Placements | numbers | Breakdown by placement |
| `people` | Age and gender | `sides`: two lists of numbers, women first, then men | Breakdown by age and gender |
| `credit` | What Meta counted as a conversion | `name` ("A click, within 7 days"), `conversions` | Results by attribution setting |
| `video` | How far people watched the video ads | `value`. In order: Shown, 3 seconds, 25%, 50%, 75%, The whole video | Video plays |

## LinkedIn Ads (`linkedin`)

| Id | What it shows | Each row | Where it comes from |
|---|---|---|---|
| `ads` | Ads, drawn | see "Ads and assets", with `engagements`. If the ad has them: `opens` and `sent` (lead form), `viewsAll` (videos), `messagesSent` and `messagesOpened` (message ads) | Ad performance report |
| `who` | Who saw the ads | `tabs`: Job function, Seniority, Company size, Industry, whichever you have. Each with numbers | Demographics report. LinkedIn hides small groups, and one person can be in several, so the rows can add up to less or more than the total |
| `formats` | Ad formats | numbers | Ads, by format |
| `forms` | Lead forms | `campaign`, `opens`, `sent` | Lead form opens and leads |
| `reach` | People reached | `reach`, `impressions` | Reach by campaign. Pass a `total` row too if LinkedIn gives one: `{"rows": [...], "total": {"reach": 31000, "impressions": 180000}}`. Never add reach up yourself |

## Reddit Ads (`reddit`)

| Id | What it shows | Each row | Where it comes from |
|---|---|---|---|
| `communities` | Communities | numbers | Breakdown by community |
| `keywords` | Keywords | numbers | Breakdown by keyword |
| `placement` | Feed and conversation pages | numbers | Breakdown by placement |
| `devices` | Devices, by operating system | numbers | Breakdown by operating system |
| `ads` | Ads, in a plain table | `campaign`, numbers | Ads |

## Another platform

Give the channel its own `id` and `name`, and any report you like with its own layout:

```json
"tiktok": {"ages": {"title": "Ages", "kind": "bars", "dim": "Age", "cols": ["spend", "clicks", "ctr", "conversions"], "rows": [{"name": "25 to 34", "spend": 900, "impressions": 70000, "clicks": 610, "conversions": 12}]}}
```

`kind` is `bars`, `split` (for two to four rows) or `table`.
