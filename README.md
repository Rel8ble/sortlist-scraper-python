# Sortlist scraper in Python: export marketing, design and IT agency leads to JSON / CSV

Sortlist scraper Python tutorial: pull any [Sortlist](https://www.sortlist.com) agency directory (advertising, digital marketing, SEO, web design, app development... in any country or city) into clean JSON rows with website, team size, budget range, founding year, revenue, offices with GPS, services, industries, languages, LinkedIn and other social links, ratings and client reviews. No browser, no login, no Sortlist account.

> I built this actor; it's a paid tool on Apify ([Sortlist Scraper](https://apify.com/rel8ble/sortlist-scraper), $0.75 per 1,000 agencies, no start fee). This repo is a free, MIT-licensed example of how to call it from Python and Node and what to do with the data.

Who this is for: anyone who sells to agencies (white-label SEO, ads or dev work, SaaS for marketers, partnerships, recruiting), and anyone building an agency database. Clutch has a similar list but sits behind Cloudflare; Sortlist's directories are public.

## Quick start (Python)

```bash
pip install "apify-client>=3"
```

```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")

run = client.actor("rel8ble/sortlist-scraper").call(run_input={
    "startUrls": [
        "https://www.sortlist.com/advertising/united-states-us",
        "https://www.sortlist.com/digital-marketing/united-kingdom-gb",
    ],
    "maxResultsPerDirectory": 100,   # 0 = the whole directory
    "scrapeDetails": True,           # founding year, revenue, offices, social links, reviews
    "requireWebsite": True,          # skipped agencies are not charged
    "minTeamSize": 10,
})

for a in client.dataset(run.default_dataset_id).iterate_items():
    print(a["name"][:35], "|", a["website"], "|", a["teamSize"], "|", a["city"], "|", a["founded"])
```

Get your token at https://console.apify.com/settings/integrations.

## The full example: CSV + partnership shortlist

[`example.py`](example.py) runs the actor, writes `sortlist_agencies.csv` and prints a summary plus a shortlist of established agencies that do **not** already sell the service you want to resell to them (SEO by default).

```bash
pip install -r requirements.txt
export APIFY_TOKEN=<YOUR_APIFY_TOKEN>          # Windows: set APIFY_TOKEN=...
python example.py                              # US advertising agencies, 100 rows
python example.py https://www.sortlist.com/digital-marketing/united-kingdom-gb --limit 200 --service "web"
```

Real output on the 20-agency "Top Advertising Agencies in the United States" directory (scraped 28 Oct 2026):

```
Saved 20 agencies to sortlist_agencies.csv

   20  Top Advertising Agencies in the United States

Countries: US 13, AE 2, ES 1, FR 1, IN 1, GB 1
Team size: 1-9 5, 10-49 7, 50-249 4, 250+ 4
Website 20/20 | LinkedIn 18/20 | budget 18/20 | revenue 9/20
Already sell 'seo': 11/20

Partnership shortlist (no 'seo' on their service list):
agency                         fit  team since revs  city               website
DASH TWO                         7    11  2009   25  Inglewood          https://dashtwo.com
SWC Partnership - part of the    7    30  2014   17  Greater London     https://swcpartnership.com
Expert Book Publisher            6   200  2016  118  Pasadena           https://expertbookpublisher.com
Ghostwriting Assistance          6   250  2014   58  Houston            https://www.ghostwritingassistance.com
ADVIDS                           6    89  2012   23  San Francisco      https://www.advids.co
Burhani Media Solutions LLC      6    10  2011    5  Pembroke Pines     https://burhanimediasol.com
Excella PPC                      4     5  2018    5  Kyiv               https://excellappc.com
Studio FLF                       2     5  2020   12  Paris              https://www.flfcorporate.com
Video Traffic Nerd               2     2  2024    1  Palm Beach County  https://videotrafficnerd.com/case-studies/
```

The fit score adds points for 10+ people, founded in 2018 or earlier, 5+ reviews, a minimum budget of $3,000+ and a LinkedIn page. The `linkedin` column in the CSV is usually where the outreach starts. Note that a "United States" directory also lists foreign agencies that serve US clients (Dubai, Madrid, Paris above), so filter on `countryCode` if you need local ones.

## Node.js

```bash
npm install apify-client
```

```javascript
import { ApifyClient } from 'apify-client';

const client = new ApifyClient({ token: '<YOUR_APIFY_TOKEN>' });
const run = await client.actor('rel8ble/sortlist-scraper').call({
    startUrls: ['https://www.sortlist.com/advertising/united-states-us'],
    maxResultsPerDirectory: 0,   // the whole directory
    scrapeDetails: false,        // directory data only: 100 agencies per request
});
const { items } = await client.dataset(run.defaultDatasetId).listItems();
console.log(items.length, 'advertising agencies');
```

## curl

```bash
curl -X POST "https://api.apify.com/v2/acts/rel8ble~sortlist-scraper/run-sync-get-dataset-items?token=<YOUR_APIFY_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"startUrls":["https://www.sortlist.com/advertising/united-states-us"],"maxResultsPerDirectory":20}'
```

## Input

| Field | Default | What it does |
|---|---|---|
| `startUrls` | US advertising directory | Sortlist directory pages: a service (`/digital-marketing`), a service in a country, state or city (`/advertising/united-states-us`), any Sortlist domain (`sortlist.fr`, `.de`, `.es`...) |
| `maxResultsPerDirectory` | 100 | Agencies saved per directory URL; 0 = the whole directory |
| `scrapeDetails` | true | Opens each agency page for founding year, revenue, all offices with GPS, social links, per-service budgets, awards, reviews |
| `maxReviewsPerAgency` | 10 | Client reviews kept per row (0-50), no extra requests |
| `requireWebsite` | false | Skip agencies with no website (not charged) |
| `minRating` / `minReviews` | - / 0 | Quality filters (not charged) |
| `minTeamSize` / `maxTeamSize` | 0 / 0 | Team size range, 0 = no limit (not charged) |
| `minBudget` | 0 | Skip agencies whose largest listed budget is below this (not charged) |

## What a row looks like

A real row from 28 Oct 2026, trimmed (the full row also has `description`, `serviceDetails` with per-service budgets, `offices`, `awards`, `reviews`, `reviewSummary`, `logo`):

```json
{
  "name": "DASH TWO",
  "website": "https://dashtwo.com",
  "tagline": "Expertise in the Science of Digital. And the Art of Outdoor.",
  "address": "DASH TWO, South Locust Street, Inglewood, CA, USA",
  "city": "Inglewood",
  "countryCode": "US",
  "teamSize": 11,
  "founded": 2009,
  "revenue": 10000000,
  "budgetMin": 3000,
  "budgetMax": 1000000,
  "rating": 5,
  "reviewCount": 25,
  "services": ["Outdoor Advertising", "Online Advertising", "Media Planning", "Advertising", "Event", "Influencer Marketing"],
  "industries": ["Music", "Banking & Financials", "Food", "Marketing & Advertising", "Media", "Beauty", "Entertainment & Events"],
  "languages": ["en", "es", "it", "vi", "pt", "ur"],
  "socialLinks": ["https://www.linkedin.com/company/dash-two", "https://facebook.com/dashtwoinc", "https://x.com/dashtwo"],
  "projectsCount": 13,
  "verified": true,
  "worksRemotely": false,
  "registrationNumber": "3557013",
  "memberSince": "2022-08-13",
  "url": "https://www.sortlist.com/agency/dash-two-2",
  "directory": "Top Advertising Agencies in the United States",
  "position": 4
}
```

## Pricing

$0.75 per 1,000 agencies (pay per result), no start fee, same price with or without agency-page details. Agencies skipped by your filters, duplicates and failed requests are never charged.

| Agencies | Cost |
|---|---|
| 20 | $0.015 |
| 100 | $0.075 |
| 1,000 | $0.75 |
| 10,000 | $7.50 |

The Apify free plan ($5 of monthly credit) covers about 6,600 agencies a month.

## Limits

- No e-mails or phone numbers: Sortlist routes contact through its own briefs. Feed the `website` column into a contact extractor (for example [website-contact-scraper-python](https://github.com/Rel8ble/website-contact-scraper-python)).
- Revenue, founding year, awards and the AI review summary appear only when the agency publishes them, and need `scrapeDetails` on.
- Results come in Sortlist's own order.
- Reviewer names are personal data; treat them accordingly (GDPR).

## Related

- [yellowpages-scraper-python](https://github.com/Rel8ble/yellowpages-scraper-python): local business leads
- [houzz-scraper-python](https://github.com/Rel8ble/houzz-scraper-python): contractor and home-services leads
- [website-tech-stack-detector-python](https://github.com/Rel8ble/website-tech-stack-detector-python): see which tools an agency's site runs
- Tutorial: [Building agency lead lists from Sortlist with Python](https://dev.to/rel8ble/building-agency-lead-lists-from-sortlist-with-python-1jpj)

Store page: https://apify.com/rel8ble/sortlist-scraper

## License

MIT. Sortlist is a trademark of its owner; this project is not affiliated with Sortlist.
