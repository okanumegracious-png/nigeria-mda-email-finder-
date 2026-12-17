# Nigeria MDA Email Finder

A small, reproducible crawler for finding publicly displayed contact email addresses on the official websites listed in the supplied MDA workbook. Results are grouped by normalized website domain and retain the page path where each address was found.

## Project contents

- `input/mdas_with_urls.xlsx` — the supplied 32-row MDA source workbook.
- `scripts/find_emails.py` — Crawl4AI-based crawler and email extractor.
- `scripts/url_patterns.json` — contact/about/support URL path filters.
- `output/` — extraction outputs (generated after crawling).

## Setup

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
playwright install chromium
```

## Run against all workbook websites

```bash
python scripts/run_mda_batch.py --input input/mdas_with_urls.xlsx --output output/mda_emails.xlsx --verbose
```

## Run the generic skill CLI

```bash
python scripts/find_emails.py https://example.gov.ng --max-depth 2 --max-pages 25 -j -o output/emails.json
python scripts/find_emails.py --from-file cached-page.md -q
```

The crawler stays on each starting domain and prioritizes contact, support, about, team, email, inquiry, and directory pages. It does not bypass logins, CAPTCHAs, access controls, or robots restrictions. Results are leads, not proof that an address is monitored or current; verify before bulk outreach. No email address is fabricated when a site cannot be reached or does not publish one.
