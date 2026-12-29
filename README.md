# PPC report skill for Claude, Codex and Cursor

Your AI reads your ad accounts and makes the monthly client report: a PPC dashboard your client can click through, and one page of text to go with it. It's a free, open-source Claude skill that works in Codex and Cursor too. You can [click through the finished dashboard](https://adplug.app/ppc-report-template) first.

![The PPC report skill in Claude: AdPlug reads five ad platforms, then the finished dashboard is clicked through, tab by tab](images/ppc-report-dashboard.gif)

*How it works, with made-up numbers. A real report takes longer.*

**Install it** in Claude Code, Codex or Cursor:

```bash
npx skills add adplug-app/ppc-report-skill
```

In Claude in the browser or the desktop app, [download the zip](https://github.com/adplug-app/ppc-report-skill/releases/latest/download/ppc-report.zip), open **Plugins**, **Add**, **Upload plugin**, and choose the file as it is. Code execution has to be on in Claude's settings.

**Then [connect AdPlug](#connect-adplug) and paste this**, with the brackets filled in and your client's own lead count attached:

> Use the PPC report skill and AdPlug to make [client]'s report for last month against the month before. Use only these accounts: [account names]. Their lead count by platform for both months is attached, and a lead is [a quote request or a call]. The target is [how many] leads at [cost] each, on a budget of [amount], and it's for [their CMO]. Don't change anything in the accounts.

## Connect AdPlug

[AdPlug](https://adplug.app) is our own hosted connector, and we made this skill too. It lets your AI read Google Ads, Microsoft Ads, Meta Ads, LinkedIn Ads and Reddit Ads. AdPlug is approved by Google for the Google Ads API.

[Create a free account](https://adplug.app) and connect your ad accounts there. A free account connects one ad platform, and you can attach exports for the others. Then add AdPlug to your AI app:

| Your app | What to do |
|---|---|
| **Claude** (browser or desktop app) | Open **Plugins**, **Add**, **Add custom connector**. Name it `AdPlug`, paste `https://api.adplug.app/mcp`, click **Continue**, then **Add**. Sign in and click **Approve**. |
| **Claude Code** | Run `claude mcp add --transport http --scope user adplug https://api.adplug.app/mcp`. Then type `/mcp` in Claude Code, pick `adplug` and sign in. |
| **Codex** | Run `codex mcp add adplug --url https://api.adplug.app/mcp` and sign in when your browser opens. |
| **Cursor** | In **Settings**, open **MCP** and add a server called `adplug` with the URL `https://api.adplug.app/mcp`. Sign in when Cursor asks. |
| **ChatGPT** | Install [AdPlug from the plugin directory](https://chatgpt.com/plugins/plugin_asdk_app_6a57d43e98c881919c69955b71824f6b). ChatGPT takes uploaded skills on its Business, Enterprise, Healthcare and Edu plans only, if your workspace allows it. On any other plan, use [the dashboard file and a prompt](https://adplug.app/ppc-report-template#no-skill). |

To check it, ask your AI: "Is AdPlug connected, and which ad platforms can you see?"

Rather not connect anything? The skill [works from exports](#from-exports-instead) too, and you don't need an AdPlug account for that.

### Or install both at once

In Claude Code and Codex, you can install the skill as a plugin instead. AdPlug's address is already in it, so you only have to sign in.

Claude Code:

```bash
claude plugin marketplace add adplug-app/ppc-report-skill
claude plugin install ppc-report@ppc-report-skill
```

Codex:

```bash
codex plugin marketplace add adplug-app/ppc-report-skill
codex plugin add ppc-report@ppc-report-skill
```

### The skill only reads

The skill tells your AI which reading tools to use, and to leave the rest alone. AdPlug itself can change campaigns, so add a second lock: set AdPlug's change tools to "Always ask" in Claude, or AdPlug's permission to "Allow read-only tools" in ChatGPT. In Claude Code, Codex and Cursor, don't auto-approve them.

## What's in the PPC report

The dashboard is a PPC report template in one HTML file, and the skill fills it in. It opens in any browser, even offline. [See the example](examples/ppc-report-dashboard.html), filled in with made-up numbers (download it, then open it).

| Page | What's on it |
|---|---|
| **Overview** | Spend, leads, cost per lead and qualified leads against the target, what changed, and the one thing you need from the client |
| **Compare** | The channels side by side, and a verdict for each campaign, such as keep, fix or watch |
| **Google Ads report** | Each search ad with its numbers and a verdict, headlines and descriptions, sitelinks, callouts and other assets, Performance Max assets, search terms, keywords and Quality Score, devices, day and hour, impression share |
| **Microsoft Ads report** | Search terms, impression share, LinkedIn profile data by industry and job function, and ads |
| **Meta Ads report** | Each ad with its text, frequency, cost per conversion and a verdict, placements, age and gender |
| **LinkedIn Ads report** | Each ad with its text, cost per conversion, engagement and a verdict, job function, seniority, company size and industry, formats and lead forms |
| **Reddit Ads report** | Communities, keywords, placements and ads |
| **Budget** | Spend against budget, and what might happen if you moved some of it |
| **Notes** | What happened, why, what's next, and one ask |

The Google, Meta and LinkedIn pages show the ads right after the trend, so your client can see which ones work and which to replace. An ad that hasn't spent enough to judge says "Too early".

If there's no data for something, it's left out. The skill tells you what's missing and how to get it.

You also get the text for the email: a summary under 60 words, up to three findings, up to three next steps with dates, and one ask.

## From exports instead

Export campaigns by day from each ad platform, for last month and the month before. From Google, Microsoft and Meta, also export one row per campaign per month, with search impression share (Google and Microsoft) or frequency (Meta). For the ad reports, add the ads from each platform and the assets report from Google. Attach the files and your client's own lead count, then paste this:

> Use the PPC report skill to make last month's report for [client] against the month before. I've attached the ad platform exports for both months and their own lead count by platform. A lead is [a quote request or a call]. The target is [how many] leads at [cost] each, on a budget of [amount], and it's for [their CMO].

Want to try it first? [`examples/`](examples) has four export files for a made-up company, and the dashboard they turn into. Attach the four files and paste this:

> Use the PPC report skill to make November's report for Acme Safety Training from the four files I've attached. A lead is a quote request or a call. The target is 300 leads at $150 each.

## Send it to a client

- **As a PDF.** Open the file in your browser, print it and choose Save as PDF. Every tab prints.
- **As a link.** Publish it from Claude, or upload it to Google Drive and share it with your client's email only.
- **As the file.** It opens in any browser.

A public link opens for anyone who has it, and your client's numbers are in the file.

## What it can't do

- **It doesn't refresh.** The numbers stay as they were when you made the dashboard, so you make a new one each month.
- **It can't know how many leads your client really got.** Two ad platforms can count the same lead, so the total comes from your client. Without their count, the report shows each platform on its own and says so.
- **It can't tell you why something happened if the data doesn't show it.** Then it says "cause not known yet".
- **It can make mistakes.** It checks its own totals, but check them yourself before a client does.

## What leaves your computer

- The skill is text files and one Python script. The script runs where your AI runs, uses nothing but Python itself and sends nothing anywhere.
- With AdPlug, your AI asks `https://api.adplug.app/mcp` for the numbers, and AdPlug gets them from the ad platform. Reports aren't kept. AdPlug logs which tool was called, for which ad account and when.
- AdPlug never stores your ad platform passwords. It keeps an encrypted access token for each platform, and the token never goes to your AI app.
- What your AI reads, from AdPlug or from your files, goes to the company behind it, under that app's own terms.

[Privacy policy](https://adplug.app/privacy) · [Terms](https://adplug.app/terms)

## What's in this repo

| Folder | What it is |
|---|---|
| `plugins/ppc-report/skills/ppc-report/` | The skill: `SKILL.md`, the PPC rules, how to read each ad platform, the dashboard and the script that fills it in |
| `plugins/ppc-report/` | The same skill as a plugin, with AdPlug's address |
| `examples/` | Four made-up export files and the finished dashboard |

## Report a problem

[Open an issue](https://github.com/adplug-app/ppc-report-skill/issues), or email [support@adplug.app](mailto:support@adplug.app). Leave client names and numbers out of issues: everyone can read them.

## Licence

MIT. See [LICENSE](LICENSE). The AdPlug name, logo and mascot aren't part of it.
