---
name: ppc-report
description: "Build a monthly PPC client report from live ad accounts (through AdPlug) or from ad platform exports: a filled-in dashboard the client can click through in a browser, with a page for each channel with its ads, headlines and sitelinks, and one page of text with findings, next steps and one ask. Works with Google Ads, Microsoft Ads, Meta Ads, LinkedIn Ads, Reddit Ads and any other platform that exports to CSV or Excel. Use it whenever someone wants a PPC report, a client report, a monthly or weekly ads report, a paid ads dashboard, an ad performance or ad creative report, a report from CSV exports, or asks why leads, sales or cost per lead moved last month, even if they never say 'report'. Leads and online shops."
---

# PPC report

Turn a month of ad numbers into something a client reads in two minutes: did we hit the target, why, what happens next.

*Made by AdPlug (adplug.app). This skill reads your ad accounts through AdPlug, our own connector to Google Ads, Microsoft Ads, Meta Ads, LinkedIn Ads and Reddit Ads. The skill only reads, and never changes a campaign. It works from exports too, and you don't need an AdPlug account for that. The skill itself is text files and one Python script, and the script sends nothing anywhere.*

The numbers are the easy part. A report earns trust when the count is the client's own, the reason has evidence, and it admits what isn't known.

## 1. Ask first, in one message

Ask only for what the user hasn't given you:

- **Client and period.** Default: the last full month against the month before, plus the same month last year if they have it.
- **What counts as a lead or a sale**, and which conversion on each platform matches it.
- **The client's own count** of leads or sales from ads, by channel, from their CRM or shop. Qualified leads or revenue too, if they track them.
- **Targets**: how many, at what cost each, or what return.
- **Budget** for the month, by channel.
- **Who reads it**: a founder, a CMO, a marketing manager.
- **Anything that changed off the platforms**: the website, prices, stock, a form, a holiday.

If they can't get something, go ahead without it and say in the report what's missing. Never fill a gap with a guess.

## 2. Get the data

**With AdPlug.** Look for AdPlug's tools in this session (`adplug_get_status` is one). If they're there, use them: [references/adplug.md](references/adplug.md) has the exact reads for each platform. Confirm each account by name first, and only read. Never preview or make a change. If a platform isn't connected or needs reconnecting, use its export if they attached one. If there's no export, or it had no ads that month, leave its page out and say so in one line.

**If AdPlug isn't there,** offer both ways in your first message, together with the questions above:

- Connect AdPlug, so there's nothing to export, this month or next. Give the steps for the app they're in, from [references/adplug.md](references/adplug.md).
- Attach exports: campaigns by day, for both months, from each platform.

If they pick exports, or have already attached some, carry on with those and don't bring AdPlug up again.

**From exports.** Read every CSV or Excel file they attach. [references/exports.md](references/exports.md) says which columns to look for and the traps in each platform's file.

The client's own count of leads or sales never comes from AdPlug or an ad platform. It comes from the client.

## 3. Work out what happened

Read [references/ppc-rules.md](references/ppc-rules.md) before you write a finding. The ones that catch most people out:

- Never add conversions from different platforms together. Two platforms can claim the same lead. The total is the client's own count, and cost per lead is all spend divided by that count.
- When cost per conversion moves, say which half moved: cost per click, or conversion rate.
- If conversions drop suddenly and clicks hold, ask about tracking before you blame the ads.
- No evidence, no cause. "Cause not known yet" is a fine sentence.

## 4. Build the dashboard

1. Read [references/dashboard-data.md](references/dashboard-data.md) and [references/channel-reports.md](references/channel-reports.md). Write a short script that turns the files, or the saved AdPlug replies, into `report.json`.
2. Run `python3 scripts/build_dashboard.py report.json client-report.html`. It fills in `assets/dashboard.html`, prints every total and rate it worked out, and lists the channel reports on the page, the ones left out and any problems.
3. Check that the Google, Meta and LinkedIn pages have their ads, drawn from the real words, so the client can see which ones work and which to replace.
4. Look at "Left out". If you have that data, add it. If you don't, tell the user what would add it.
5. Fix each problem and run it again. Write the text from the numbers it prints, not from memory.

Leave the dashboard's design as it is, so it looks the same every month. If something doesn't fit, put it in the note under that report, or in `notes.missing`.

If you can't run Python, edit a copy of `assets/dashboard.html`: replace only the block between `REPORT DATA STARTS` and `REPORT DATA ENDS`. Then work out the totals yourself and check them twice. In that file, `reports` is a list for each channel with the layout included, so change the rows and delete the reports you have no data for.

## 5. Write the text

Follow [references/report-text.md](references/report-text.md). The shape never changes:

- **Summary**, under 60 words: the client's own count and its cost, against the target, then the main reason.
- **Up to 3 findings**, under 30 words each: a number and its reason.
- **Up to 3 next steps**, each with a person and a date.
- **One ask** of the client.

Give the user the dashboard file and the text. If they ask how to send it, there are three ways:

- **As a PDF.** Open the file in a browser and print it to PDF. Every tab is printed.
- **As a link.** In Claude, make the dashboard an artifact and let the user share it. In Google Drive or on their own hosting, they upload the file. Tell them a public link opens for anyone who has it, and the client's numbers are in the file.
- **As the file itself.** It's one HTML file and it opens in any browser.

The dashboard is a picture of one month. Its numbers don't refresh, so make a new one each month.

## 6. Check it before you hand it over

- Work every total out again from the raw rows. Spend by channel adds up to total spend.
- Every number in the text is in the data, with the same rounding.
- The dates, time zone, currency and what counts as a conversion are written down.
- Everything you didn't get or couldn't check is listed.
- Google Ads has its own row, with the exact cost Google charged. Never include the agency's fee in it.

Tell the user what you checked and what they still have to check. Then stop: the user sends it. Don't email, post or share it, and don't change anything in an ad account. If the report says a campaign should be paused, that's a next step for a person.
