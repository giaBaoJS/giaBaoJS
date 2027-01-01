"""Live facts for the README (run daily by the profile's GitHub Action, or by hand).

Writes data/data.json: App Store version, which Foldy games are live on the App Store (and since when), latest
Foldy Toons episode (+ its thumbnail), the contribution calendar and the current streak, the season and the part of
the day in Ho Chi Minh City.
Needs `gh` (or GH_TOKEN) for the contribution calendar; everything else is public.
"""
import datetime as dt, json, os, re, subprocess, urllib.request
from pathlib import Path

ROOT = Path(os.environ.get("README_ROOT", "/tmp/rdm2"))
DATA = ROOT / "data"
APP_ID = "6826731572"
CHANNEL = "UC_mEDL3ZXxtZWT7bGbOM_0A"
# every app of the universe: README key -> App Store id (an app in App Review has no lookup result yet)
GAMES = dict(peekafold="6826731572", frenzy="6846454854", freeze="6846459310", boom="6851727446",
             stack="6851093372", peel="6851737431", quack="6851750484",
             planet="6855012542")
LOGIN = "giaBaoJS"
VN = dt.timezone(dt.timedelta(hours=7))


def get(url, tries=4):
    import time
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "readme-builder"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read()
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(3 * (i + 1))


def appstore():
    r = json.loads(get(f"https://itunes.apple.com/lookup?id={APP_ID}"))["results"][0]
    return dict(name=r["trackName"], version=r["version"], updated=r["currentVersionReleaseDate"][:10],
                released=r["releaseDate"][:10])


def stores(old=None):
    """{key: {name, version, released}} for each game the App Store already sells; the rest are still in review.
    Apple's lookup sometimes answers from an old copy (a batch asked on 2026-12-27 missed two games out the day
    before), so a missing game is asked again on its own and in a few stores, and a game once seen live stays live."""
    found = {}

    def take(query):
        try:
            res = json.loads(get("https://itunes.apple.com/lookup?" + query))["results"]
        except Exception as e:
            print("lookup failed", query, e)
            return
        for r in res:
            for k, i in GAMES.items():
                if str(r.get("trackId")) == i and k not in found:
                    found[k] = dict(name=r["trackName"], version=r["version"], released=r["releaseDate"][:10])

    take("id=" + ",".join(GAMES.values()) + "&country=us")
    for c in ("us", "gb", "au", "ca"):
        for k, i in GAMES.items():
            if k not in found:
                take(f"id={i}&country={c}")
    for k, v in (old or {}).items():
        found.setdefault(k, v)
    return {k: found[k] for k in GAMES if k in found}


def toons():
    t = get(f"https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL}").decode()
    eps = []
    for e in re.findall(r"<entry>(.*?)</entry>", t, re.S):
        title = re.search(r"<title>(.*?)</title>", e).group(1).replace("&amp;", "&")
        if "Foldy Toons" not in title:
            continue
        vid = re.search(r"<yt:videoId>(.*?)<", e).group(1)
        eps.append(dict(title=re.sub(r"[^\w\s'.,!?&:-]", "", re.sub(r"\s*\|\s*Foldy Toons.*", "", title)).strip(), id=vid,
                        date=re.search(r"<published>(.*?)</published>", e).group(1)[:10]))
    latest = eps[0]
    (DATA / "toon.jpg").write_bytes(get(f"https://i.ytimg.com/vi/{latest['id']}/oar2.jpg"))
    return dict(latest=latest, count_in_feed=len(eps))


def calendar():
    q = """query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{totalContributions
      weeks{contributionDays{date contributionCount}}}}}}"""
    out = subprocess.run(["gh", "api", "graphql", "-f", f"query={q}", "-f", f"l={LOGIN}"], capture_output=True,
                         text=True, check=True).stdout
    cal = json.loads(out)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    today = dt.datetime.now(VN).date().isoformat()
    days = [d for d in days if d["date"] <= today]
    # streak: consecutive days with contributions, ending today (or yesterday if today is still empty)
    i = len(days) - 1
    if days[i]["contributionCount"] == 0:
        i -= 1
    streak = 0
    while i >= 0 and days[i]["contributionCount"] > 0:
        streak += 1
        i -= 1
    last_active = next((d["date"] for d in reversed(days) if d["contributionCount"] > 0), None)
    idle = (dt.date.fromisoformat(today) - dt.date.fromisoformat(last_active)).days if last_active else 99
    weeks = [[d["contributionCount"] for d in w["contributionDays"]] for w in cal["weeks"]]
    return dict(total=cal["totalContributions"], streak=streak, idle_days=idle, weeks=weeks)


# Tết (lunar new year) dates, first day; the season runs from 10 days before to 7 days after.
TET = {2027: "2027-02-06", 2028: "2028-01-26", 2029: "2029-02-13", 2030: "2030-02-03"}
# Mid-Autumn (15th day of the 8th lunar month); the season runs from 10 days before to the day itself.
TRUNG_THU = {2027: "2027-09-15", 2028: "2028-10-03", 2029: "2029-09-22", 2030: "2030-09-12"}


def season(today):
    y = today.year
    for table, before, after, name in [(TET, 10, 7, "tet"), (TRUNG_THU, 10, 0, "midautumn")]:
        for yy in (y, y + 1):
            if yy in table:
                d = dt.date.fromisoformat(table[yy])
                if d - dt.timedelta(days=before) <= today <= d + dt.timedelta(days=after):
                    return name
    if today.month == 12 and today.day >= 10:
        return "christmas"
    if today.month == 10 and today.day >= 20:
        return "halloween"
    return "none"


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    now = dt.datetime.now(VN)
    old = json.loads((DATA / "data.json").read_text()) if (DATA / "data.json").exists() else {}

    def safe(name, fn):  # a source that is down keeps yesterday's value instead of breaking the README
        try:
            return fn()
        except Exception as e:
            print("keep old", name, e)
            return old.get(name, {})
    d = dict(generated=now.isoformat(timespec="minutes"), appstore=safe("appstore", appstore), stores=safe("stores", lambda: stores(old.get("stores"))), toons=safe("toons", toons),
             calendar=safe("calendar", calendar), season=season(now.date()), daypart="day" if 6 <= now.hour < 18 else "night")
    (DATA / "data.json").write_text(json.dumps(d, indent=1))
    print(json.dumps({k: v for k, v in d.items() if k != "calendar"}, indent=1), "streak", d["calendar"]["streak"],
          "idle", d["calendar"]["idle_days"], "total", d["calendar"]["total"])


if __name__ == "__main__":
    main()
