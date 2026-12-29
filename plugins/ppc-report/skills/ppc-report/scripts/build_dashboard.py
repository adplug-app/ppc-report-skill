#!/usr/bin/env python3
"""Fill in the report dashboard and check the numbers. Standard library only.

    python3 scripts/build_dashboard.py report.json client-report.html

It prints every total and rate it worked out, so the text can be written from them, which channel reports are on the page
and which export each missing one needs, then a list of problems. It writes the file even when there are problems. Fix them
and run it again.
"""
import json
import re
import sys
from pathlib import Path

if len(sys.argv) != 3:
    sys.exit(__doc__)
data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
assets = Path(__file__).resolve().parent.parent / "assets"
template = (assets / "dashboard.html").read_text(encoding="utf-8")
layouts = json.loads((assets / "report-blocks.json").read_text(encoding="utf-8"))
problems = []

need = ["client", "period", "before", "pulled", "timeZone", "currency", "result", "targets", "channels", "campaigns", "daily", "text"]
missing = [k for k in need if k not in data]
if missing:
    sys.exit("report.json is missing: " + ", ".join(missing))

sym = data["currency"]["symbol"]
ids = [c["id"] for c in data["channels"]]
FIELDS = ("spend", "impressions", "clicks", "conversions")
known = lambda values: sum(v for v in values if v is not None) if any(v is not None for v in values) else None


def money(v):
    if v is None:
        return "n/a"
    return f"{sym}{v:,.2f}" if 0 < v < 20 else f"{sym}{v:,.0f}"


def side(rows, channels, when, crm):
    live = [r[when] for r in rows if r.get(when)]
    t = {k: sum(r.get(k) or 0 for r in live) for k in FIELDS}
    t["leads"], t["qualified"], t["revenue"] = (known([(c.get(crm) or {}).get(k) for c in channels]) for k in ("leads", "qualified", "revenue"))
    return t


def line(name, t, platform):
    out = [f"spend {money(t['spend'])}"]
    if t.get("leads") is not None:
        out.append(f"{t['leads']:,} {data['result']['many']}" + (f" at {money(t['spend'] / t['leads'])}" if t["leads"] else ""))
    if t.get("qualified") is not None:
        out.append(f"{t['qualified']:,} qualified" + (f" at {money(t['spend'] / t['qualified'])}" if t["qualified"] else ""))
    if t.get("revenue") is not None and t["spend"]:
        out.append(f"revenue {money(t['revenue'])}, {t['revenue'] / t['spend']:.2f} back per {sym}1")
    if platform:
        out.append(f"{t['conversions']:,} platform conversions" + (f" at {money(t['spend'] / t['conversions'])}" if t["conversions"] else ""))
        if t["clicks"]:
            out.append(f"click {money(t['spend'] / t['clicks'])}, conversion rate {t['conversions'] / t['clicks']:.1%}")
        if t["impressions"]:
            out.append(f"click-through rate {t['clicks'] / t['impressions']:.2%}")
    print(f"  {name}: " + "; ".join(out))


for row in data["campaigns"]:
    name = f"{row.get('channel')} / {row.get('name')}"
    if row.get("channel") not in ids:
        sys.exit(f"{name}: there's no channel with the id '{row.get('channel')}'")
    for when in ("now", "before"):
        for k in FIELDS:
            v = (row.get(when) or {}).get(k, 0)
            if not isinstance(v, (int, float)):
                sys.exit(f"{name}: {when}.{k} has to be a plain number, not {v!r}")
        m = row.get(when) or {}
        if m.get("clicks", 0) > m.get("impressions", 0) > 0:
            problems.append(f"{name}: more clicks than impressions ({when})")
    if row.get("verdict") not in ("keep", "fix", "watch", "early"):
        problems.append(f"{name}: the verdict has to be keep, fix, watch or early")
    share = row.get("searchShare")
    if share and not 97 <= sum(share.values()) <= 103:
        problems.append(f"{name}: search impression share adds up to {sum(share.values())}%, not about 100%")
    months, target = [row[k] for k in ("now", "before") if row.get(k)], data["targets"].get("costPerLead")
    spent, got = sum(m["spend"] for m in months), sum(m["conversions"] for m in months)
    if target and got < 10 and spent / target < 10 and row.get("verdict") in ("keep", "fix"):
        problems.append(f"{name}: only {got} conversions on {money(spent)} over both months. Too early to judge?")

for when, crm, month in (("now", "crm", data["period"]), ("before", "crmBefore", data["before"])):
    print(f"\n{month['name']}")
    line("Total", side(data["campaigns"], data["channels"], when, crm), False)
    for c in data["channels"]:
        rows = [r for r in data["campaigns"] if r["channel"] == c["id"]]
        t = side(rows, [c], when, crm)
        line(c["name"], t, True)
        for key, total in (("spend", t["spend"]), ("leads", t["leads"])):
            days = ((data["daily"].get(when) or {}).get(c["id"]) or {}).get(key) or []
            if days and len(days) != month["days"]:
                problems.append(f"{c['name']}, {month['name']}: {len(days)} days of {key}, the month has {month['days']}")
            if days and total is not None and abs(sum(days) - total) > max(1, total * 0.005):
                problems.append(f"{c['name']}, {month['name']}: daily {key} adds up to {sum(days):,.0f}, the total is {total:,.0f}")
    print("  Campaigns:")
    for r in sorted((r for r in data["campaigns"] if r.get(when)), key=lambda r: -r[when]["spend"]):
        line(f"  {r['channel']} / {r['name']}", r[when], True)

for crm in ("crm", "crmBefore"):
    counts = [(c.get(crm) or {}).get("leads") for c in data["channels"]]
    if None in counts and any(v is not None for v in counts):
        problems.append(f"{crm}: some channels have a count and some don't, so the total cost is wrong. Set 'leads' to null in all of them, or 0 where the client had none.")

# --- The channel reports: you give the rows, assets/report-blocks.json has the title, the columns and the drawing. ---
TEXT = {"campaign", "group", "status", "match", "strength", "format", "expectedCtr", "adRelevance", "landingPage"}
# Not every ad or asset has these, so a row without them is fine.
SOMETIMES = {"strength", "frequency", "ownClicks", "adClicks", "views3", "viewsAll", "engagements", "opens", "sent", "messagesSent", "messagesOpened"}
WORKED_OUT = {"ctr": ("clicks", "impressions"), "cpc": ("spend", "clicks"), "conversionRate": ("conversions", "clicks"), "costPerConversion": ("spend", "conversions"), "sentRate": ("sent", "opens"), "seen": ("impressions", "reach"), "cpm": ("spend", "impressions"), "engagementRate": ("engagements", "impressions"), "watched3": ("views3", "impressions"), "watchedAll": ("viewsAll", "impressions"), "openRate": ("messagesOpened", "messagesSent")}


def check_rows(where, rows, cols):
    wanted = [k for c in cols for k in WORKED_OUT.get(c, (c,))]
    for r in rows:
        if not r.get("name"):
            problems.append(f"{where}: a row has no name")
        for k in wanted:
            if k not in r and k in SOMETIMES:
                continue
            if k not in r and where.split(".")[1] != "rivals":
                problems.append(f"{where}: '{r.get('name')}' has no {k}. Use null if the export hides it.")
            elif k not in TEXT and r.get(k) is not None and not isinstance(r[k], (int, float)):
                sys.exit(f"{where}: {k} of '{r.get('name')}' has to be a plain number, not {r[k]!r}")


def check_ads(where, rows, target):
    """What a preview is drawn from, and whether a verdict has enough behind it."""
    for r in rows:
        name = r.get("name")
        for k in ("headlines", "descriptions"):
            if r.get(k) is not None and not (isinstance(r[k], list) and all(isinstance(x, str) for x in r[k])):
                sys.exit(f"{where}: {k} of '{name}' has to be a list of texts")
        if r.get("image") and not str(r["image"]).startswith("data:image/"):
            problems.append(f"{where}: the picture of '{name}' is a web address, which stops working after a while. It was left out. Put the picture itself in as data:image/..., or leave it out and the format is drawn.")
            del r["image"]
        if r.get("verdict") not in (None, "keep", "fix", "watch", "early"):
            problems.append(f"{where}: the verdict of '{name}' has to be keep, fix, watch or early")
        if target and r.get("verdict") in ("keep", "fix") and (r.get("conversions") or 0) < 10 and (r.get("spend") or 0) / target < 10:
            problems.append(f"{where}: '{name}' has {r.get('conversions') or 0} conversions on {money(r.get('spend') or 0)}. Too early to call it? Use 'early'.")
        if len(str(r.get("line") or "").split()) > 14:
            problems.append(f"{where}: the line under '{name}' is long. Keep it under 12 words.")


def check_assets(where, rows, seen):
    """Rows of asset reports are never added up. These two catch a row that was counted twice or not merged."""
    names = set()
    for r in rows:
        key = (r.get("name"), r.get("campaign"), r.get("group"))
        if key in names:
            problems.append(f"{where}: '{r.get('name')}' is there twice. Add those rows up.")
        names.add(key)
        if (r.get("impressions") or 0) > seen * 1.02 + 1:
            problems.append(f"{where}: '{r.get('name')}' was shown {r['impressions']:,} times, more than the channel's {seen:,}. Counted twice?")


def numbers(block):
    """Every row with numbers in it, for the check against the channel's total."""
    for r in block.get("rows") or []:
        yield from r.get("sides", [r])


given, shown, absent = data.get("reports") or {}, [], []
built = {}
for c in data["channels"]:
    cid, mine = c["id"], [r for r in data["campaigns"] if r["channel"] == c["id"] and r.get("now")]
    have, layout = dict(given.get(cid) or {}) if isinstance(given.get(cid), dict) else {}, layouts.get(cid, [])
    if isinstance(given.get(cid), list):
        built[cid] = given[cid]
        continue
    for unknown in set(have) - {b["id"] for b in layout}:
        if isinstance(have[unknown], dict) and have[unknown].get("kind"):
            layout = layout + [{"id": unknown, "ask": ""}]
        else:
            problems.append(f"reports.{cid}.{unknown}: there's no report with that id. Known ids: {', '.join(b['id'] for b in layout)}")
    out = []
    for b in layout:
        where, own = f"{cid}.{b['id']}", have.get(b["id"])
        own = {"rows": own} if isinstance(own, list) else dict(own or {})
        block = {**{k: v for k, v in b.items() if k != "ask"}, **own}
        kind = block["kind"]
        if kind == "types":
            ready = len({r.get("type") for r in mine if r.get("type")}) > 1
        elif kind == "share":
            ready = any(r.get("searchShare") for r in mine)
        elif kind == "scores":
            ready = any(r.get("quality") for x in out if x["id"] == b.get("from") for r in x["rows"])
        elif kind == "heat":
            ready = bool(block.get("clicks") or block.get("conversions"))
            for k in ("clicks", "conversions"):
                grid = block.get(k)
                if grid and (len(grid) != 7 or any(len(day) != 24 for day in grid)):
                    sys.exit(f"{where}.{k}: 7 lists, Monday first, with 24 numbers each")
                if grid and abs(sum(map(sum, grid)) - sum(r["now"][k] for r in mine)) > max(2, sum(r["now"][k] for r in mine) * 0.02):
                    problems.append(f"{where}: the hours add up to {sum(map(sum, grid)):,} {k}, the channel has {sum(r['now'][k] for r in mine):,}")
        elif kind == "tabs":
            block["tabs"] = [t for t in block.get("tabs") or [] if t.get("rows")]
            ready = bool(block["tabs"])
            for t in block["tabs"]:
                check_rows(where, t["rows"], block["cols"])
                if block.get("section") == "ads":
                    check_assets(f"{where}, {t['name']}", t["rows"], sum(r["now"]["impressions"] for r in mine))
        else:
            ready = bool(block.get("rows"))
            if kind == "pairs" and any(len(r.get("sides", [])) != 2 for r in block.get("rows") or []):
                sys.exit(f"{where}: every row needs 'sides', two lists of numbers in this order: {', '.join(block['groups'])}")
            if ready and block.get("cols"):
                check_rows(where, block["rows"], block["cols"] + block.get("beams", []))
            if ready and kind == "ads":
                check_ads(where, block["rows"], data["targets"].get("costPerLead"))
            if ready and block["id"] == "keywords" and not any(r.get("quality") for r in block["rows"]):
                block["title"] = "Keywords"
            for k in ("spend", "clicks", "conversions"):
                part, total = sum(r.get(k) or 0 for r in numbers(block)), sum(r["now"][k] for r in mine)
                if ready and kind != "weeks" and part > total * 1.02 + 1:
                    problems.append(f"{where}: its {k} adds up to {part:,.0f}, more than the channel's {total:,.0f}")
        if ready:
            out.append({k: v for k, v in block.items() if v is not None})
            shown.append(f"{c['name']}: {block['title']}")
        elif b["id"] in ("groups", "groupassets", "pmax") and not any("performance max" in f"{r.get('type')} {r['name']} {r.get('short')}".lower() for r in mine):
            continue
        elif b["ask"]:
            absent.append(f"{c['name']}: {b['title']} (needs {b['ask']})")
    if out:
        built[cid] = out
data["reports"] = built
if not data["reports"]:
    del data["reports"]

months = data.get("months")
if months:
    for cid in ids:
        for k, values in (months.get(cid) or {}).items():
            if len(values) != len(months["names"]):
                sys.exit(f"months.{cid}.{k}: {len(values)} values for {len(months['names'])} months. Use null for a month with no ads.")
        for at, when in ((-1, "now"), (-2, "before")):
            spent = sum(r[when]["spend"] for r in data["campaigns"] if r["channel"] == cid and r.get(when))
            last = ((months.get(cid) or {}).get("spend") or [None, None])[at]
            if last is not None and abs(last - spent) > max(1, spent * 0.005):
                problems.append(f"months.{cid}: {months['names'][at]} has {money(last)} spend, the campaigns add up to {money(spent)}")
    if months["names"][-1] != data["period"]["start"][:7]:
        problems.append(f"months has to end with the month of the report, {data['period']['start'][:7]}")
names = {n for r in data["campaigns"] for n in (r.get("short"), r["name"])}
for ref in [x["campaign"] for x in data.get("changes") or [] if x.get("campaign")] + [v for k, v in (data.get("move") or {}).items() if k != "amount"]:
    if ref not in names:
        problems.append(f"'{ref}' in changes or move isn't the name of a campaign")
for r in data["campaigns"]:
    if r.get("now") and r.get("daily") and abs(sum(r["daily"]) - r["now"]["spend"]) > max(1, r["now"]["spend"] * 0.005):
        problems.append(f"{r['channel']} / {r['name']}: daily spend adds up to {sum(r['daily']):,.0f}, the month is {r['now']['spend']:,.0f}")

print("\nChannel reports on the page:\n" + "\n".join(f"  - {x}" for x in shown) if shown else "\nNo channel reports on the page.")
if absent:
    print("\nLeft out, because there was no data for them. Tell the user, and which export would add each one:\n" + "\n".join(f"  - {x}" for x in absent))
for name, there, what in (("Trend by month, and the last 3 and 12 months", months, "months"), ("Pacing by campaign", any(r.get("budget") and r.get("daily") for r in data["campaigns"]), "a budget and daily spend for each campaign"), ("Leads by campaign", any((r.get("crm") or {}).get("leads") is not None for r in data["campaigns"]), "crm on each campaign")):
    if not there:
        print(f"  - {name} (needs {what})")

for where, part, fields in (("text", data["text"], ("summary", "ask", "note", "season")), ("notes", data.get("notes") or {}, ("happened", "ask", "askBy", "askWhy", "counting", "missing"))):
    for k in fields:
        if part.get(k) is not None and not isinstance(part[k], str):
            sys.exit(f"{where}.{k} has to be one piece of text, not a list")
text = data["text"]
words = lambda s: len(str(s).split())
if words(text["summary"]) > 60:
    problems.append(f"The summary has {words(text['summary'])} words. Keep it under 60.")
for f in text["findings"]:
    if words(f["body"]) > 30:
        problems.append(f"The finding '{f['title']}' has {words(f['body'])} words. Keep it under 30.")
if len(text["findings"]) > 3 or len(text["next"]) > 3:
    problems.append("At most 3 findings and 3 next steps.")
for n in text["next"]:
    if not n.get("who") or not n.get("by"):
        problems.append(f"'{n.get('what')}' needs a person and a date.")
if data["client"] == "Example Ltd":
    problems.append("The client's name is still the example's.")

block = json.dumps(data, indent=2, ensure_ascii=False).replace("<", "\\u003c")
filled = re.sub(r"(/\* REPORT DATA STARTS \*/\n).*?(\n/\* REPORT DATA ENDS \*/)", lambda m: m[1] + block + m[2], template, count=1, flags=re.S)
Path(sys.argv[2]).write_text(filled, encoding="utf-8")

print(f"\nWrote {sys.argv[2]}")
if data.get("label"):
    print(f"\nReminder: the report carries the label '{data['label']}'. Right for sample data. For a real client, set 'label' to \"\".")
print("\nProblems to fix:\n" + "\n".join(f"  - {p}" for p in problems) if problems else "\nNo problems found. Now check every number in the text against the ones above.")
