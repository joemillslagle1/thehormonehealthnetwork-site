#!/usr/bin/env python3
"""Helper for notes/seo_topic_queue.md, the hormone-hub queue the daily publisher works through (2 pages a day).

    python3 tools/seo_queue.py due                 # what to publish today (America/New_York), oldest first
    python3 tools/seo_queue.py due --date 2026-12-09
    python3 tools/seo_queue.py status              # counts + next 6 items
    python3 tools/seo_queue.py release P-01 P-02   # staged pages: remove `draft: true`, set date to today (ET)
    python3 tools/seo_queue.py done H-cortisol content/articles/2026-12-10-cortisol.md
                                                   # mark an item `used` after you wrote and verified it

Rules the queue encodes:
  * 2 items per release day (seq / release fields). Catch up on anything overdue first, but never more than 4 in one run.
  * Skips items that are on hold (conditions), blocked (`needs:`), skipped, or already used.
  * `release` only touches items with status `staged`. It never builds, commits or pushes.
"""
import datetime as dt, os, re, sys
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUEUE = os.path.join(ROOT, "notes", "seo_topic_queue.md")
SITE = "https://thehormonehealthnetwork.com"
HEAD = re.compile(r"^- \*\*(?P<id>[A-Z]-[\w-]+)\*\* \| status: (?P<status>\w+) \| seq: (?P<seq>[\d-]+) \| release: (?P<release>[\d-]+) \| type: (?P<type>[\w-]+) \| url: `(?P<url>[^`]+)`")


def today(arg=None):
    return dt.date.fromisoformat(arg) if arg else dt.datetime.now(ZoneInfo("America/New_York")).date()


def load():
    lines = open(QUEUE, encoding="utf-8").read().split("\n")
    items = []
    for i, ln in enumerate(lines):
        m = HEAD.match(ln)
        if m:
            d = m.groupdict(); d["line"] = i
            j = i + 1
            while j < len(lines) and lines[j].startswith("  "):
                j += 1
            d["end"] = j
            d["block"] = "\n".join(lines[i:j])
            d["staged"] = (re.search(r"^  - staged: (.+)$", d["block"], re.M) or [None, None])[1]
            d["hold"] = "  - hold:" in d["block"]
            d["needs"] = "  - needs:" in d["block"]
            items.append(d)
    return lines, items


def save(lines):
    open(QUEUE, "w", encoding="utf-8").write("\n".join(lines))


def candidates(items, day):
    out = [i for i in items if i["status"] in ("open", "staged") and i["release"] != "-" and not i["hold"] and not i["needs"]
           and dt.date.fromisoformat(i["release"]) <= day]
    return sorted(out, key=lambda i: int(i["seq"]))


def cmd_due(args):
    day = today(args[args.index("--date") + 1] if "--date" in args else None)
    c = candidates(load()[1], day)
    overdue = [i for i in c if dt.date.fromisoformat(i["release"]) < day]
    pick = c[:4] if len(overdue) > 0 else c[:2]
    print(f"Today (ET) {day}: {len(c)} item(s) due or overdue. Publish these {len(pick)} (max 2 on time, up to 4 to catch up):\n")
    for i in pick:
        print(i["block"] + "\n")
    if not pick:
        print("Nothing due.")


def cmd_status(args):
    _, items = load()
    from collections import Counter
    print(dict(Counter(i["status"] for i in items)))
    nxt = candidates(items, dt.date(2100, 1, 1))[:6]
    print("Next up:")
    for i in nxt:
        print(f"  seq {i['seq']:>3}  {i['release']}  {i['id']:<34} {i['status']:<7} {i['url']}")


def set_status(lines, item, status, extra=None):
    ln = lines[item["line"]].replace(f"status: {item['status']} |", f"status: {status} |", 1)
    lines[item["line"]] = ln
    if extra:
        lines.insert(item["line"] + 1, extra)


def cmd_release(args):
    lines, items = load()
    byid = {i["id"]: i for i in items}
    day = today()
    done = []
    for id_ in args:
        it = byid.get(id_)
        if not it or it["status"] != "staged" or not it["staged"]:
            sys.exit(f"{id_}: not a staged item")
        path = os.path.join(ROOT, it["staged"])
        txt = open(path, encoding="utf-8").read()
        fm, sep, body = txt.partition("\n---\n")
        if "draft: true" not in fm:
            sys.exit(f"{it['staged']}: no `draft: true` line (already released?)")
        fm = re.sub(r"^draft: true\n?", "", fm, flags=re.M).replace("\n\n", "\n")
        fm = re.sub(r"^date: .*$", f"date: {day.isoformat()}", fm, count=1, flags=re.M)
        new = fm + sep + body
        # keep the dated filename in step with the release date
        base = os.path.basename(path)
        if re.match(r"\d{4}-\d\d-\d\d-", base):
            newpath = os.path.join(os.path.dirname(path), f"{day.isoformat()}-{base[11:]}")
        else:
            newpath = path
        open(newpath, "w", encoding="utf-8").write(new)
        if newpath != path:
            os.remove(path)
        rel = os.path.relpath(newpath, ROOT)
        done.append((it, rel))
    # edit queue after all files succeeded (line numbers shift as we insert, so go bottom-up)
    for it, rel in sorted(done, key=lambda x: -x[0]["line"]):
        set_status(lines, it, "used", f"  - used: {rel} -> {SITE}{it['url']} ({day.isoformat()})")
    save(lines)
    for it, rel in done:
        print(f"released {it['id']} -> {rel} (date {day})")
    print("Next: python3 tools/build.py && python3 tools/check_links.py && python3 tools/verify_sources.py " + " ".join(r for _, r in done))


def cmd_done(args):
    if len(args) < 2:
        sys.exit("usage: seo_queue.py done <ID> <content file>")
    lines, items = load()
    it = next((i for i in items if i["id"] == args[0]), None)
    if not it:
        sys.exit("unknown id")
    set_status(lines, it, "used", f"  - used: {args[1]} -> {SITE}{it['url']} ({today().isoformat()})")
    save(lines)
    print(f"marked {it['id']} used")


if __name__ == "__main__":
    cmds = {"due": cmd_due, "status": cmd_status, "release": cmd_release, "done": cmd_done}
    if len(sys.argv) < 2 or sys.argv[1] not in cmds:
        print(__doc__); sys.exit(1)
    cmds[sys.argv[1]](sys.argv[2:])
