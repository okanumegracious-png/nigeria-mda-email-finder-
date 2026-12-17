---
name: find-emails
description: Crawl websites locally with Crawl4AI to extract publicly displayed contact emails. Accepts multiple URLs and groups results by domain.
allowed-tools:
  - Read
  - Write
  - Shell
metadata:
  mcpmarket-version: 1.0.0
---

# Find Emails

Use this skill when extracting publicly displayed contact email addresses from websites. It crawls the supplied websites locally, prioritizing contact, about, support, team, inquiry, and directory pages. Results include the source page path and are grouped by normalized domain.

## Setup

```bash
pip install -r requirements.txt
playwright install chromium
```

## Usage

```bash
python scripts/find_emails.py https://example.gov.ng
python scripts/find_emails.py https://site-one.gov.ng https://site-two.gov.ng -j -o output/emails.json
python scripts/find_emails.py --from-file cached-page.md -q
```

Options: `-o/--output`, `-j/--json`, `-q/--quiet`, `--max-depth` (default 2), `--max-pages` (default 25), `--from-file`, and `-v/--verbose`.

The crawler does not bypass authentication, CAPTCHAs, access controls, or robots restrictions. Treat results as leads and verify before outreach.
