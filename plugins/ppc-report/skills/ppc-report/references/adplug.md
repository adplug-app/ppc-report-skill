# Reading the accounts with AdPlug

AdPlug connects Google Ads, Microsoft Ads, Meta Ads, LinkedIn Ads and Reddit Ads to an AI app. It's a hosted service, made by the same people as this skill. A free account connects one ad platform.

## Connect it

The user does this once. Give them only the steps for the app they're in. They need an AdPlug account (free, at adplug.app), with the ad platforms connected at adplug.app/dashboard/connections.

- **Claude (browser and desktop app).** Open Plugins, click Add, then Add custom connector. Name it `AdPlug`, paste `https://api.adplug.app/mcp`, click Continue and then Add. Click Connect if Claude asks, sign in to AdPlug and click Approve. On Claude's Team or Enterprise plan, an Owner adds it first.
- **Claude Code.** Run `claude mcp add --transport http --scope user adplug https://api.adplug.app/mcp` in a terminal. Start Claude Code, type `/mcp`, pick `adplug` and sign in.
- **Codex.** Run `codex mcp add adplug --url https://api.adplug.app/mcp`. If the sign-in page doesn't open by itself, run `codex mcp login adplug`. Then start a new chat.
- **ChatGPT.** Open Plugins, find AdPlug in the directory and install it. Click Connect, sign in and click Approve.
- **Cursor.** Open Settings, then MCP, and add a server called `adplug` with the URL `https://api.adplug.app/mcp`. Sign in when Cursor asks.

If this skill came as the PPC report plugin for Claude Code or Codex, AdPlug's address is already in it. The user only signs in.

**Check it works:** call `adplug_get_status`. It lists the connected platforms.

**When a platform has nothing to give,** use its export if the user attached one. If they didn't, leave its page out of the report, say so in one line, and carry on with the others. Never show a page of zeros.

- **It needs reconnecting, or isn't connected.** "LinkedIn Ads needs reconnecting, so it isn't in this report. You can reconnect it at adplug.app/dashboard/connections." Say it again when you hand the report over, because its spend is missing from the totals.
- **It's connected but had no ads in the report month.** "Microsoft Ads had no ads in November, so it has no page." An empty reply to the first read is enough to know, so skip the other reads. If it did spend in the month before, say how much: the client will ask why the total fell.
- **The reply is an error.** That doesn't mean "no ads". Say what failed, and don't guess.

Put the same line in `notes.missing`, so the client sees it in the dashboard too. Write it for the client: "Reddit Ads isn't in this report, because we couldn't read the account."

## Only read

AdPlug can also change campaigns. This skill never does. Use only the tools named below.

Never call a tool with `preview`, `execute`, `mutation`, `add_negatives`, `bulk_upload` or `send_conversion_event` in its name, even to "just look". Never read leads or lead form answers: they hold people's names and emails, and the report doesn't need them.

Suggest this once, when the user connects: keep AdPlug's change tools on "Always ask" in Claude, or choose "Allow read-only tools" for AdPlug in ChatGPT. In Claude Code, Codex and Cursor, don't auto-approve them.

## Before the first read

1. `adplug_get_status`, once. If it says a platform needs reconnecting, don't try to read it.
2. The platform's `list_accounts` tool, once, unless you already have the account's ID. Say each account's name back to the user and wait for a yes. Never guess between two accounts with similar names, and never open one the user didn't name.
3. Work out the dates: the report month, the month before, and the first day of the month 23 months earlier.

Each call counts as one request, and AdPlug accounts have a monthly allowance. So ask for both months in one call where the list below does, don't run the same call twice, and don't explore. Later pages of the same Google Ads query are free. If a reply says to get every page, do that only for the numbered reads below that need it.

**Save every reply to a file as soon as you get it** (`raw/google-days.json` and so on), and let your script read those files. If your app already saved a long reply to a file, use that one. Otherwise copy the columns you need into the file, with the numbers exactly as they came: every row of the reads by day, by month and by campaign, and the rows you'll show from the long lists (search terms, places, headlines). The check at the end of this page catches a row that got lost.

A value the platform doesn't give is `null` in your data, not 0.

Never use a "compare with the previous period" option. It takes the same number of days, not the calendar month.

## Google Ads

Run every query below with `google_ads_query`, with `compact` true and `page_size` 1000. Costs come in micros: divide by 1,000,000. Put your dates in, and don't end a query with a semicolon.

**1. Campaigns by month, 24 months.** Gives `campaigns`, `months`, `searchShare` and the budgets.

```
SELECT customer.descriptive_name, segments.month, campaign.id, campaign.name, campaign.advertising_channel_type, campaign_budget.id, campaign_budget.amount_micros, campaign_budget.period, customer.currency_code, customer.time_zone, metrics.cost_micros, metrics.impressions, metrics.clicks, metrics.conversions, metrics.search_impression_share, metrics.search_budget_lost_impression_share, metrics.search_rank_lost_impression_share FROM campaign WHERE segments.date BETWEEN '<first day, 23 months back>' AND '<last day of the month>' AND metrics.impressions > 0 ORDER BY segments.month DESC
```

- Impression share is only for Search campaigns. `0.0999` means "under 10%" and `0.9001` means "over 90%": leave `searchShare` out for that campaign.
- The budget is today's, per day. Multiply it by the days in the month, count a shared one (same `campaign_budget.id`) once, and ask the user if it's the month's real budget. No answer: leave the budget `null`.

**2. Campaigns by day, both months.** Gives `daily`, and each campaign's own `daily`.

```
SELECT segments.date, campaign.id, metrics.cost_micros, metrics.impressions, metrics.clicks, metrics.conversions FROM campaign WHERE segments.date BETWEEN '<first day of the month before>' AND '<last day of the month>' AND metrics.impressions > 0 ORDER BY segments.date
```

**3. Devices and networks.** Gives `devices`. For `pmax`, use the rows where the type is `PERFORMANCE_MAX`, by network. If Google only says `MIXED`, leave `pmax` out.

```
SELECT campaign.advertising_channel_type, segments.device, segments.ad_network_type, metrics.cost_micros, metrics.impressions, metrics.clicks, metrics.conversions FROM campaign WHERE segments.date BETWEEN '<first day>' AND '<last day>' AND metrics.impressions > 0
```

**4. Keywords.** Gives `keywords` and `scores`. A Quality Score of 0, or a part that says `UNSPECIFIED`, means Google has none: write `null`. The score is today's, so say so in the note.

```
SELECT campaign.name, ad_group_criterion.keyword.text, ad_group_criterion.keyword.match_type, ad_group_criterion.quality_info.quality_score, ad_group_criterion.quality_info.search_predicted_ctr, ad_group_criterion.quality_info.creative_quality_score, ad_group_criterion.quality_info.post_click_quality_score, metrics.cost_micros, metrics.impressions, metrics.clicks, metrics.conversions FROM keyword_view WHERE segments.date BETWEEN '<first day>' AND '<last day>' AND metrics.impressions > 0 ORDER BY metrics.cost_micros DESC LIMIT 25
```

The three parts, in order: `expectedCtr`, `adRelevance`, `landingPage`.

**5. Search ads.** Gives `ads`, with the words from read 6. `address` is the website from `final_urls`, then the two paths. Don't ask for the headlines here: the reply gets very long.

```
SELECT campaign.name, ad_group.name, ad_group_ad.ad.id, ad_group_ad.ad.final_urls, ad_group_ad.ad.responsive_search_ad.path1, ad_group_ad.ad.responsive_search_ad.path2, ad_group_ad.ad_strength, metrics.cost_micros, metrics.impressions, metrics.clicks, metrics.conversions FROM ad_group_ad WHERE segments.date BETWEEN '<first day>' AND '<last day>' AND ad_group_ad.ad.type = 'RESPONSIVE_SEARCH_AD' AND metrics.impressions > 0 ORDER BY metrics.cost_micros DESC LIMIT 25
```

**6. Headlines and descriptions.** Gives `lines`, and the words of each ad in read 5.

```
SELECT campaign.name, ad_group_ad.ad.id, ad_group_ad_asset_view.field_type, asset.text_asset.text, metrics.impressions, metrics.clicks, metrics.conversions FROM ad_group_ad_asset_view WHERE segments.date BETWEEN '<first day>' AND '<last day>' AND ad_group_ad_asset_view.field_type IN ('HEADLINE', 'DESCRIPTION') AND metrics.impressions > 0 ORDER BY metrics.impressions DESC LIMIT 200
```

- For each ad, take its 3 headlines and 2 descriptions with the most impressions, and name the ad after the first headline. An ad that isn't in this reply is named after its ad group ("Ad 1 in Safety courses").
- For `lines`, the same text can come back for several ads. Add those rows up for each campaign. Keep the 25 headlines and the 25 descriptions shown most.
- `{KeyWord:Safety Courses}` means Google puts the search in there. Write the words after the colon, and if that's the same as another headline, add the two up.

**7. Sitelinks, callouts and other assets.** Gives `extras`.

```
SELECT campaign_asset.field_type, asset.id, asset.name, asset.sitelink_asset.link_text, asset.callout_asset.callout_text, asset.structured_snippet_asset.header, asset.structured_snippet_asset.values, asset.call_asset.phone_number, segments.asset_interaction_target.interaction_on_this_asset, metrics.impressions, metrics.clicks, metrics.conversions FROM campaign_asset WHERE segments.date BETWEEN '<first day>' AND '<last day>' AND campaign_asset.field_type IN ('SITELINK', 'CALLOUT', 'STRUCTURED_SNIPPET', 'CALL', 'AD_IMAGE') AND metrics.impressions > 0 ORDER BY metrics.impressions DESC LIMIT 200
```

- **Each asset has two rows in each campaign, true and false, with the same impressions. Count the impressions once.** The clicks where `interaction_on_this_asset` is true are `ownClicks`, and where it's false they're `adClicks`. Add up the conversions of both.
- An asset used in several campaigns comes back once for each. Add those up, by its text.
- Write "Phone number" for a call asset, not the number. Many images have no real name: call them "Image 1" and so on.
- No sitelinks in the reply? They may be set for the whole account. Run it once more with `FROM customer_asset` and `customer_asset.field_type`, unless you also need read 12.

**8. Hour by day.** Gives `hours`. Hours with nothing in them aren't returned: write 0. The hours are in the account's own time zone (`customer.time_zone`). If the client's customers live in another one, say so in the note.

```
SELECT segments.day_of_week, segments.hour, metrics.clicks, metrics.conversions FROM customer WHERE segments.date BETWEEN '<first day>' AND '<last day>'
```

**9. `google_ads_conversion_performance`** for the month. Gives `actions`: `action_name` and `conversions`. Ignore its cost per conversion.

**10. `google_ads_search_terms`** for the month, `page_size` 100. Gives `terms`, sorted by spend. One page is enough. The same term can come back for several ad groups, so add those rows up. `ADDED` is "Added", `EXCLUDED` is "Excluded" and `NONE` is "Not added". Performance Max terms have no status.

For 9 and 10, `date_range` is `"YYYY-MM-DD,YYYY-MM-DD"`. Read `cost_raw`, not `cost`.

**11. Places.** Gives `places`, by the state or region people were in, for Search campaigns. The region comes back as `geoTargetConstants/21137`: the number at the end is its ID.

```
SELECT campaign.advertising_channel_type, segments.geo_target_region, metrics.cost_micros, metrics.impressions, metrics.clicks, metrics.conversions FROM user_location_view WHERE segments.date BETWEEN '<first day>' AND '<last day>' AND campaign.advertising_channel_type = 'SEARCH' AND metrics.impressions > 0 ORDER BY metrics.cost_micros DESC
```

Add up each region, keep up to 12 that spent the most, and get their names:

```
SELECT geo_target_constant.id, geo_target_constant.name, geo_target_constant.country_code FROM geo_target_constant WHERE geo_target_constant.id IN (<the IDs>)
```

If the regions are in more than one country, add the country to the name. Google can't place everyone, so the rows can add up to less than the total.

**12. Performance Max assets.** Only if the account has a Performance Max campaign. Gives `groupassets`, and the asset groups' names and strength.

```
SELECT campaign.name, asset_group.id, asset_group.name, asset_group.ad_strength, asset_group_asset.field_type, asset.id, asset.name, asset.text_asset.text, asset.youtube_video_asset.youtube_video_title, metrics.impressions, metrics.clicks, metrics.conversions FROM asset_group_asset WHERE segments.date BETWEEN '<first day>' AND '<last day>' AND campaign.advertising_channel_type = 'PERFORMANCE_MAX' AND metrics.impressions > 0 ORDER BY metrics.impressions DESC LIMIT 200
```

`groups` needs each asset group's own numbers. With one asset group in a campaign, they're the campaign's. With more, skip read 11 and run this instead:

```
SELECT campaign.name, asset_group.name, asset_group.ad_strength, metrics.cost_micros, metrics.impressions, metrics.clicks, metrics.conversions FROM asset_group WHERE segments.date BETWEEN '<first day>' AND '<last day>' AND metrics.impressions > 0 ORDER BY metrics.cost_micros DESC
```

**Keep one Google report at 14 requests or fewer, the account list included.** The reads above fit in that.

## Microsoft Ads

`microsoft_ads_performance` with `start_date`, `end_date` and `max_rows` 5000. The rows are in `rows`. Numbers come as text, so strip commas and `%`. If the reply has `truncated`, rows are missing: ask for fewer days.

1. `report_type` "daily", 24 months if the account has six campaigns or fewer (if you don't know, assume it does). Each row is a campaign and a day: `TimePeriod`, `CampaignName`, `CampaignId`, `Spend`, `Impressions`, `Clicks`, `Conversions`. Gives `campaigns`, `daily` and `months`. With more campaigns, read the two months and leave `months` out, or ask before you spend more requests on it.
2. `microsoft_ads_list` with `entity_type` "campaigns": `Name`, `CampaignType` and `DailyBudget`. The budget is today's, per day. Multiply it by the days in the month and ask the user if it's the month's real budget. A campaign on a shared budget may not show its own.
3. "share_of_voice", the month, then 4. the month before. Gives `searchShare` for search campaigns: `ImpressionSharePercent` is `won`, `ImpressionLostToBudgetPercent` is `lostToBudget` and `ImpressionLostToRankAggPercent` is `lostToRank`. If one is blank, leave `searchShare` out for that campaign. It holds the client's own share only, so there's no `rivals` report.
5. "professional_demographics". Gives `profile`. The rows are by day, with `CompanyName`, `IndustryName` and `JobFunctionName`: add them up three times, once for each. There's no spend in it.
6. "search_query". Gives `terms`: the term is `SearchQuery`. The same one can come back for several ad groups or keywords, so add those rows up.
7. "keyword". Gives `keywords`: `Keyword`, `BidMatchType` and `QualityScore`. The parts of the score aren't there. A blank score is `null`.
8. "ad". Gives `ads`: `AdId`, `AdType`, `AdGroupName`, `CampaignName` and the numbers. The ad's words aren't in it, so name each one after its ad group ("Ad 1 in Safety courses").

If the user isn't sure what Microsoft counts as a conversion, `report_type` "conversion" lists each `Goal` with `AllConversions`. That number can be higher than `Conversions`, so use it for the names only.

AdPlug doesn't give Microsoft devices or networks. Leave those two out, or use an export.

## Meta Ads

`meta_ads_performance` with `limit` 500. Read `spend_raw`.

1. `report_type` "campaign", `time_increment` "monthly", 24 months, `attribution_windows` `["1d_click","7d_click","1d_view"]`. Gives `campaigns`, `months` and `frequency`, and `credit` from `conversions_by_window`.
2. "daily", both months. Gives `daily`, and each campaign's own `daily`. If read 1 shows more than three campaigns in these months, use "daily_account" instead: it's one row a day, and the long reply is a problem in most apps.
3. "ad", the month. Gives the numbers and `frequency` in `ads`. `conversions.video_view` is `views3`.
4. `meta_ads_list` with `entity_type` "ads", `fields` `["name","creative"]` and `limit` 500: which creative each ad uses.
5. `meta_ads_list` with `entity_type` "creatives", `fields` `["name","body","title","call_to_action_type","object_type","video_id"]` and `limit` 500. Match them by the creative's ID, and ignore the ones no ad in read 3 uses: `body` is `text`, `title` is `headline`, and `call_to_action_type` is `button` ("LEARN_MORE" is "Learn more"). If the ad's name is only a code, name it after its headline, or the first words of its text. A `video_id` means "Video", otherwise "Image". Don't ask for `asset_feed_spec` or `object_story_spec`: the reply gets very long. An ad made from an existing post can come without its words.
6. "campaign", `time_increment` 7, the last 56 days of the month. Gives `tired`. Weeks with no ads are missing. Leave out a first or last week with only a few days of ads. Pick the campaign whose frequency rose the most.
7. "account", `breakdowns` "publisher_platform,platform_position". Gives `placements`.
8. "account", `breakdowns` "age,gender". Gives `people`.
9. `meta_ads_list` with `entity_type` "campaigns" and `fields` `["name","objective","daily_budget","lifetime_budget"]`.
10. `meta_ads_list` with `entity_type` "adsets" and `fields` `["name","daily_budget","lifetime_budget","attribution_spec"]`: the attribution setting for the notes, and the budget when it isn't on the campaign.
11. `meta_ads_get` with `entity_type` "account", the account's ID as `entity_id` and `fields` `["name","currency","timezone_name"]`.

- `conversions` is a list of events that overlap. Pick the one that matches the client's lead or sale and use it everywhere. Never add two events.
- Use `conversions.link_click` for clicks, everywhere. `clicks` counts likes and profile taps too. An event that isn't in the list means 0.
- Attribution windows overlap too: "7d_click" already holds "1d_click". For `credit`, take the 1-day click, then the 7-day click minus the 1-day click, then the 1-day view.
- People whose gender Meta doesn't know have their own rows. Leave them out of `people` and say so in the note.
- What isn't there: how many watched a video to the end, whether an ad is a carousel, and the split by picture, text and headline. Leave out `video` and `parts`, or use an export.
- Meta's picture addresses stop working after a while, so never put one in the report. The dashboard draws the format.

## LinkedIn Ads

LinkedIn's "campaigns" are `campaign_groups` in AdPlug, and its ad sets are `campaigns`. Mostly `linkedin_ads_performance` with `start_date` and `end_date`. Read `spend_raw`.

1. `report_type` "campaign_group", the month, then 2. the month before. Gives `campaigns`.
3. "daily", up to 24 months. Gives `daily` and `months`. A date can have several rows, with no campaign on them: add them up, and leave out each campaign's own `daily`. If the account runs many ad sets every day, read the two months only and leave `months` out.
4. "creative". Gives `leads` and the numbers in `ads`: `engagements`, `video_completions` as `viewsAll`, and `sends` and `opens` as `messagesSent` and `messagesOpened` for message ads. Leave those out when they're 0 because the ad is another format.
5. `linkedin_ads_list` with `entity_type` "creatives", `include_content` true and `limit` 500. Gives the words in `ads`, matched by the ad's ID (`id` here, `creative_id` in read 4). In `ad_copy`: `intro_text` is `text`, `headline` (or `media_title`) is `headline`, `cta_label` is `button`, and `ad_format`, or the start of `media_id`, is `format`. Clean the text first: `@[Acme](urn:li:...)` is "Acme" and `\(` is "(". An ad with no `ad_copy`, often a boosted post, has no words: leave them out. If its name is only a number too, call it "Video post 1" or "Post 1". It's a video if `video_views` isn't 0. If you can't tell the format, leave `format` out. Add up read 4 by format for `formats`, with the ads you couldn't tell as "Format not given". An ad here names only its ad set (`campaign_id`). If more than one campaign ran, read `report_type` "campaign" for the month too: it gives each ad set's `campaign_group_id`, so you know each ad's campaign.
6. "conversion". What the account counts as a conversion, by name, after a click and after only seeing the ad.
7. "demographics", one call each with `demographic_type` "MEMBER_JOB_FUNCTION", "MEMBER_SENIORITY", "MEMBER_COMPANY_SIZE" and "MEMBER_INDUSTRY". Gives `who`. A 0 for clicks, conversions or spend can mean LinkedIn hid a small number: write `null`. If the whole account had 0 conversions that month, 0 is right.
8. `linkedin_ads_targeting_lookup` with `action` "resolve_urns" and the `urn` of the rows you'll show (up to 10 for each, by impressions), all at once, to get their names. Company sizes already are names: `SIZE_11_TO_50` is "11 to 50 people".
9. Only if read 4 shows leads: "lead_gen", for the month. Gives `forms`: `form_opens` and `leads`. Its rows are ad sets, so name them after the ad set. LinkedIn doesn't give form opens for each ad here.

- `conversions` is only what happened on the website. Leads from LinkedIn's own forms are in `leads`. Use the one that matches the client's lead, or both added together if the client counts both.
- `clicks` is every click, on the company's name and "see more" too. Use it everywhere. `landing_page_clicks`, people who went to the website, is only in read 4: put it in a note if most clicks didn't get there.
- `totalBudget` on a campaign is for its whole life, not for the month. Ask the user for the month's budget.
- LinkedIn's days are in UTC.
- Leave `reach` out. Take it from an export if the client needs it.

## Reddit Ads

`reddit_ads_performance` with `start_date`, `end_date` (always both) and `max_rows` 5000. The rows are in `rows`. Read `spend_raw`, not `spend`. If the reply has `truncated`, rows are missing: ask for fewer days.

1. `report_type` "daily_campaign". Each row is a campaign and a day: `date`, `campaign_name`, `campaign_id`, `spend_raw`, `impressions`, `clicks`, `key_conversions`. Gives `campaigns`, `daily` and `months`. Reddit refuses a start date more than 730 days ago, so start on the first day of the oldest whole month inside that. With more than six campaigns, read the two months only and leave `months` out. The account's time zone is in `date_range` and its currency in `currency`.
2. `reddit_ads_list` with `entity_type` "campaigns" and the `account_id`: `name`, `objective` and `budget`. A budget has an `amount` and a `type`: `DAILY_SPEND` is per day, `LIFETIME_SPEND` is for the campaign's whole life. No `budget` means it sits on the ad groups, so ask the user for the month's budget.
3. "community". Gives `communities`.
4. "keyword". Gives `keywords`.
5. "placement". Gives `placement`: the feed and the comments pages.
6. "device". Gives `devices`, by operating system.
7. "ad". Gives `ads`: `ad_name` and the numbers. The post's words aren't in it.

In 3 to 7, for the month only, each row names its community, keyword, placement or system in a text field. Look at the first row to see what it's called.

- `key_conversions` is what Reddit reports as the account's key conversions. If the client counts something else, `report_type` "conversions" splits them by event for each campaign: `conversions` holds `lead`, `sign_up`, `purchase` and others, each with `click_through` and `view_through`. Leads from Reddit's own forms are in `lead_form_leads`.
- If a `note` says that only delivery metrics are shown, conversions are unknown: write `null`, not 0. The same goes for rows with no `key_conversions`.

## Check the reading

Two calls on each platform cover the same month: the one by month or by campaign, and the one by day. Add both up. Spend, impressions and clicks have to match, give or take a few cents of rounding. If they don't, a row went missing on the way: open the saved files, find it and fix it before you build. Read an account's total once more only if you still can't explain the gap.

Then say in one line per platform: the account's name, the dates, how many campaigns, total spend, and how many requests you used.
