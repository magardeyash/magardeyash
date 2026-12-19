"""
Refresh data/profile_data.json from the live GitHub GraphQL + REST APIs,
then rebuild all profile SVGs in assets/.

Uses GITHUB_TOKEN from the environment (provided automatically in GitHub Actions).
Falls back gracefully to a public GraphQL-less scrape of github.com/users/<login>/contributions
if no token is set (useful for local testing).
"""

import datetime as dt
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from collections import Counter

USERNAME = os.environ.get("GH_USERNAME", "magardeyash")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(ROOT, "data", "profile_data.json")


def http_request(url, data=None, headers=None):
    hdrs = {"User-Agent": f"{USERNAME}-profile-telemetry/1.0"}
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, data=data, headers=hdrs)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8", errors="replace")


def compute_streaks(days):
    """days: list of {'date': 'YYYY-MM-DD', 'count': int, 'level': int}, sorted asc."""
    longest = 0
    longest_start = longest_end = ""
    cur = 0
    start = ""
    for d in days:
        if d["count"] > 0:
            if cur == 0:
                start = d["date"]
            cur += 1
            if cur > longest:
                longest = cur
                longest_start = start
                longest_end = d["date"]
        else:
            cur = 0

    current = 0
    cur_start = cur_end = ""
    rev = list(reversed(days))
    idx = 1 if (rev and rev[0]["count"] == 0) else 0
    while idx < len(rev) and rev[idx]["count"] > 0:
        if current == 0:
            cur_end = rev[idx]["date"]
        cur_start = rev[idx]["date"]
        current += 1
        idx += 1

    best_day = max(days, key=lambda x: x["count"]) if days else {"date": "", "count": 0, "level": 0}
    active_days = sum(1 for d in days if d["count"] > 0)
    return {
        "active_days": active_days,
        "current_streak": current,
        "current_streak_start": cur_start,
        "current_streak_end": cur_end,
        "longest_streak": longest,
        "longest_streak_start": longest_start,
        "longest_streak_end": longest_end,
        "best_day": best_day,
    }


def fetch_graphql():
    now_year = dt.date.today().year
    prev_year = now_year - 1
    query = """
    query($login: String!, $prevFrom: DateTime!, $prevTo: DateTime!, $curFrom: DateTime!, $curTo: DateTime!) {
      user(login: $login) {
        login
        name
        bio
        isHireable
        websiteUrl
        createdAt
        followers { totalCount }
        following { totalCount }
        repositories(first: 100, privacy: PUBLIC, ownerAffiliations: OWNER, orderBy: {field: PUSHED_AT, direction: DESC}) {
          totalCount
          nodes {
            name
            isFork
            homepageUrl
            pushedAt
            languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
              edges {
                size
                node { name }
              }
            }
          }
        }
        recent: contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
                contributionLevel
              }
            }
          }
        }
        prevYear: contributionsCollection(from: $prevFrom, to: $prevTo) {
          contributionCalendar { totalContributions }
        }
        curYear: contributionsCollection(from: $curFrom, to: $curTo) {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
              }
            }
          }
        }
      }
    }
    """
    variables = {
        "login": USERNAME,
        "prevFrom": f"{prev_year}-01-01T00:00:00Z",
        "prevTo": f"{prev_year}-12-31T23:59:59Z",
        "curFrom": f"{now_year}-01-01T00:00:00Z",
        "curTo": f"{now_year}-12-31T23:59:59Z",
    }
    level_map = {
        "NONE": 0,
        "FIRST_QUARTILE": 1,
        "SECOND_QUARTILE": 2,
        "THIRD_QUARTILE": 3,
        "FOURTH_QUARTILE": 4,
    }
    body = json.dumps({"query": query, "variables": variables}).encode("utf-8")
    raw = http_request(
        "https://api.github.com/graphql",
        data=body,
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json",
        },
    )
    payload = json.loads(raw)
    if "errors" in payload:
        raise RuntimeError(f"GraphQL errors: {payload['errors']}")
    u = payload["data"]["user"]
    all_repos = u["repositories"]["nodes"]
    non_forks = [r for r in all_repos if not r["isFork"]]
    forks = [r for r in all_repos if r["isFork"]]
    live_demos = [r for r in non_forks if r.get("homepageUrl") and r["homepageUrl"].strip()]

    lang_totals = Counter()
    for r in non_forks:
        for edge in r["languages"]["edges"]:
            lang_totals[edge["node"]["name"]] += edge["size"]
    tot_b = sum(lang_totals.values()) or 1
    lang_list = [
        {"name": l, "bytes": b, "pct": round(b * 100.0 / tot_b, 1)}
        for l, b in lang_totals.most_common()
    ]

    days_recent = []
    for w in u["recent"]["contributionCalendar"]["weeks"]:
        for d in w["contributionDays"]:
            days_recent.append({
                "date": d["date"],
                "count": d["contributionCount"],
                "level": level_map.get(d["contributionLevel"], 0),
            })
    days_recent.sort(key=lambda x: x["date"])

    mc = Counter()
    for w in u["curYear"]["contributionCalendar"]["weeks"]:
        for d in w["contributionDays"]:
            mc[d["date"][:7]] += d["contributionCount"]
    monthly = [{"month": f"{now_year}-{m:02d}", "count": mc.get(f"{now_year}-{m:02d}", 0)} for m in range(1, 13)]

    streaks = compute_streaks(days_recent)
    return {
        "generated_at": dt.date.today().isoformat(),
        "user": {
            "login": u["login"],
            "name": u["name"] or USERNAME,
            "bio": u["bio"] or "",
            "hireable": bool(u["isHireable"]),
            "blog": u["websiteUrl"] or "",
            "created_at": u["createdAt"][:10],
            "public_repos": len(all_repos),
            "owned_repos": len(non_forks),
            "fork_repos": len(forks),
            "live_deployments": len(live_demos),
            "followers": u["followers"]["totalCount"],
            "following": u["following"]["totalCount"],
            "forks": [r["name"] for r in forks],
        },
        "contributions": {
            "total_last_year": u["recent"]["contributionCalendar"]["totalContributions"],
            "total_2025": u["prevYear"]["contributionCalendar"]["totalContributions"],
            "total_2026": u["curYear"]["contributionCalendar"]["totalContributions"],
            **streaks,
            "range_start": days_recent[0]["date"] if days_recent else "",
            "range_end": days_recent[-1]["date"] if days_recent else "",
            "monthly_2026": monthly,
            "days": days_recent,
        },
        "languages": lang_list,
        "live_repos": [
            {"name": r["name"], "homepage": r["homepageUrl"]}
            for r in live_demos
        ],
    }


def fetch_public_fallback():
    """Fallback when GITHUB_TOKEN isn't provided (local dry runs)."""
    with open(DATA_PATH, encoding="utf-8") as f:
        existing = json.load(f)
    html = http_request(f"https://github.com/users/{USERNAME}/contributions", headers={"Accept": "text/html"})
    tips = dict(re.findall(r'for="(contribution-day-component-\d+-\d+)"[^>]*>(.*?)</tool-tip>', html, re.S))
    days = []
    for item in re.finditer(r'<td[^>]*data-date="(\d{4}-\d{2}-\d{2})"[^>]*>', html):
        tag = item.group(0)
        d = item.group(1)
        lvl_m = re.search(r'data-level="(\d+)"', tag)
        id_m = re.search(r'id="(contribution-day-component-[^"]+)"', tag)
        lvl = int(lvl_m.group(1)) if lvl_m else 0
        cid = id_m.group(1) if id_m else ""
        t = tips.get(cid, "")
        cnt_m = re.match(r'\s*(\d+)\s+contribution', t)
        cnt = int(cnt_m.group(1)) if cnt_m else 0
        days.append({"date": d, "count": cnt, "level": lvl})
    days.sort(key=lambda x: x["date"])
    if days:
        streaks = compute_streaks(days)
        now_year = dt.date.today().year
        mc = Counter()
        for d in days:
            if d["date"].startswith(f"{now_year}-"):
                mc[d["date"][:7]] += d["count"]
        existing["generated_at"] = dt.date.today().isoformat()
        existing["contributions"].update({
            "total_last_year": sum(d["count"] for d in days),
            "total_2026": sum(d["count"] for d in days if d["date"].startswith(f"{now_year}-")),
            **streaks,
            "range_start": days[0]["date"],
            "range_end": days[-1]["date"],
            "monthly_2026": [{"month": f"{now_year}-{m:02d}", "count": mc.get(f"{now_year}-{m:02d}", 0)} for m in range(1, 13)],
            "days": days,
        })
    return existing


def main():
    if TOKEN:
        print("Fetching live profile data via GitHub GraphQL API...")
        data = fetch_graphql()
    else:
        print("No GITHUB_TOKEN set; refreshing contributions via public fallback...")
        data = fetch_public_fallback()

    os.makedirs(os.path.dirname(DATA_PATH), exist_ok=True)
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    print(f"Updated {DATA_PATH}: {data['contributions']['total_last_year']} contributions, "
          f"current={data['contributions']['current_streak']}d, "
          f"longest={data['contributions']['longest_streak']}d")

    builder = os.path.join(ROOT, "build_svgs.py")
    subprocess.run([sys.executable, builder], check=True)


if __name__ == "__main__":
    main()
