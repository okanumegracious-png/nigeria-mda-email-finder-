# Nigeria MDA Email Finder

A reproducible Crawl4AI project for finding publicly displayed contact email addresses on the 32 MDA entries supplied in the original Excel workbook.

## Project contents

- `input/mdas_with_urls.csv` — normalized CSV copy of the 32 MDA rows and website URLs from the supplied workbook.
- `output/mda_email_leads.csv` — first-pass public email leads and source references. Blank addresses mean not confirmed yet, not that the organization has no email.
- `scripts/find_emails.py` — Crawl4AI crawler and email extractor.
- `scripts/run_mda_batch.py` — runs the crawler across the MDA CSV and exports an XLSX workbook.
- `scripts/url_patterns.json` — contact/about/support URL filters.
- `SKILL.md` — project-local find-emails skill instructions.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
playwright install chromium
```

## Crawl all supplied MDA websites

```bash
python scripts/run_mda_batch.py --input input/mdas_with_urls.csv --output output/mda_emails.xlsx --verbose
```

## Generic skill CLI

```bash
python scripts/find_emails.py https://example.gov.ng --max-depth 2 --max-pages 25 -j -o output/emails.json
python scripts/find_emails.py --from-file cached-page.md -q
```

The crawler stays on each starting domain and prioritizes contact, support, about, team, email, inquiry, and directory pages. It does not bypass logins, CAPTCHAs, access controls, or robots restrictions. Results are leads, not proof that an address is monitored or current; verify before bulk outreach. The committed lead sheet is a first-pass public-site research result, not a completed Crawl4AI run. No email address is fabricated when a site cannot be reached or does not publish one.
