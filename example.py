"""Sortlist agency leads -> CSV + a partnership shortlist.

Runs the Sortlist Scraper actor on Apify (https://apify.com/rel8ble/sortlist-scraper),
saves every agency to sortlist_agencies.csv and prints:
  - how many agencies came back per directory, countries, team-size bands
  - how many list a website, a LinkedIn page, a budget, revenue
  - a shortlist of established agencies that do NOT already sell a service you
    want to white-label to them (SEO by default), best fit first

Usage:
    pip install -r requirements.txt
    export APIFY_TOKEN=<YOUR_APIFY_TOKEN>
    python example.py
    python example.py https://www.sortlist.com/digital-marketing/united-kingdom-gb --limit 200 --service seo
"""
import argparse
import csv
import os
from collections import Counter

from apify_client import ApifyClient

ACTOR_ID = "rel8ble/sortlist-scraper"
DEFAULT_URLS = ["https://www.sortlist.com/advertising/united-states-us"]

COLUMNS = [
    "name", "website", "city", "countryCode", "teamSize", "founded", "revenue",
    "budgetMin", "budgetMax", "rating", "reviewCount", "projectsCount", "verified",
    "worksRemotely", "services", "industries", "languages", "linkedin", "url", "directory", "position",
]


def linkedin(agency):
    return next((l for l in agency.get("socialLinks") or [] if "linkedin.com" in l), "")


def sells(agency, service):
    return any(service in s.lower() for s in agency.get("services") or [])


def fit(agency, service):
    """0 = already sells the service. Otherwise higher = better partner."""
    if sells(agency, service):
        return 0
    score = 0
    score += 2 if (agency.get("teamSize") or 0) >= 10 else 0
    score += 2 if agency.get("founded") and agency["founded"] <= 2018 else 0
    score += 1 if (agency.get("reviewCount") or 0) >= 5 else 0
    score += 1 if (agency.get("budgetMin") or 0) >= 3000 else 0
    score += 1 if linkedin(agency) else 0
    return score


def band(size):
    if not size:
        return "unknown"
    if size < 10:
        return "1-9"
    if size < 50:
        return "10-49"
    if size < 250:
        return "50-249"
    return "250+"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("urls", nargs="*", default=DEFAULT_URLS, help="Sortlist directory URLs")
    p.add_argument("--limit", type=int, default=100, help="agencies per directory (0 = all)")
    p.add_argument("--service", default="seo", help="service you want to resell to agencies")
    p.add_argument("--out", default="sortlist_agencies.csv")
    args = p.parse_args()

    client = ApifyClient(os.environ.get("APIFY_TOKEN", "<YOUR_APIFY_TOKEN>"))
    run = client.actor(ACTOR_ID).call(run_input={
        "startUrls": args.urls,
        "maxResultsPerDirectory": args.limit,
        "scrapeDetails": True,      # founding year, revenue, offices, social links
        "requireWebsite": True,     # skipped agencies are not charged
        "maxReviewsPerAgency": 0,
    })
    rows = list(client.dataset(run["defaultDatasetId"]).iterate_items())
    if not rows:
        print("No agencies returned. Check the directory URL.")
        return

    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore")
        w.writeheader()
        for a in rows:
            flat = dict(a)
            for k in ("services", "industries", "languages"):
                flat[k] = "; ".join(a.get(k) or [])
            flat["linkedin"] = linkedin(a)
            w.writerow(flat)
    print(f"Saved {len(rows)} agencies to {args.out}\n")

    for d, n in Counter(a.get("directory") for a in rows).items():
        print(f"{n:5}  {d}")
    print("\nCountries:", ", ".join(f"{c} {n}" for c, n in Counter(a.get("countryCode") for a in rows).most_common(6)))
    bands = Counter(band(a.get("teamSize")) for a in rows)
    print("Team size:", ", ".join(f"{b} {bands[b]}" for b in ("1-9", "10-49", "50-249", "250+", "unknown") if bands[b]))
    n = len(rows)
    print(f"Website {sum(bool(a.get('website')) for a in rows)}/{n} | LinkedIn {sum(bool(linkedin(a)) for a in rows)}/{n}"
          f" | budget {sum(bool(a.get('budgetMin')) for a in rows)}/{n} | revenue {sum(bool(a.get('revenue')) for a in rows)}/{n}")
    print(f"Already sell '{args.service}': {sum(sells(a, args.service) for a in rows)}/{n}")

    shortlist = sorted((a for a in rows if fit(a, args.service) > 0),
                       key=lambda a: (fit(a, args.service), a.get("reviewCount") or 0), reverse=True)[:15]
    print(f"\nPartnership shortlist (no '{args.service}' on their service list):")
    print(f"{'agency':30} {'fit':>3} {'team':>5} {'since':>5} {'revs':>4}  {'city':18} website")
    for a in shortlist:
        print(f"{a['name'][:30]:30} {fit(a, args.service):>3} {a.get('teamSize') or '':>5} {a.get('founded') or '':>5} "
              f"{a.get('reviewCount') or 0:>4}  {(a.get('city') or '')[:18]:18} {a.get('website')}")


if __name__ == "__main__":
    main()
