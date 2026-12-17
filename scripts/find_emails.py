#!/usr/bin/env python3
"""Crawl official websites and extract publicly displayed email addresses."""
from __future__ import annotations
import argparse, asyncio, json, re, sys
from collections import defaultdict, deque
from pathlib import Path
from urllib.parse import urljoin, urlparse, urldefrag

EMAIL_RE = re.compile(r"(?i)(?<![\\w.+-])[A-Z0-9._%+-]+@[A-Z0-9.-]+\\.[A-Z]{2,}(?![\\w.-])")
DEFAULT_PATTERNS = ["contact", "support", "about", "team", "email", "reach", "staff", "inquiry", "enquir", "get-in-touch", "directory"]

def normalize_url(url: str) -> str:
    url = url.strip()
    if not url: return ""
    if not urlparse(url).scheme: url = "https://" + url
    return urldefrag(url)[0]

def extract_emails(text: str) -> set[str]:
    return {e.strip(".,;:()[]{}<>\\\"'").lower() for e in EMAIL_RE.findall(text or "")}

def read_patterns() -> list[str]:
    p = Path(__file__).with_name("url_patterns.json")
    try: return json.loads(p.read_text(encoding="utf-8")).get("url_patterns", DEFAULT_PATTERNS)
    except Exception: return DEFAULT_PATTERNS

def is_relevant(url: str, patterns: list[str]) -> bool:
    path = urlparse(url).path.lower()
    return any(p.strip("*").lower() in path for p in patterns if p.strip("*"))

async def crawl(urls: list[str], max_depth: int, max_pages: int, verbose: bool) -> dict:
    try:
        from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig
    except ImportError:
        raise SystemExit("Missing dependency. Install with: pip install -r requirements.txt && playwright install chromium")
    patterns = read_patterns()
    results: dict[str, dict[str, set[str]]] = defaultdict(lambda: defaultdict(set))
    async with AsyncWebCrawler(config=BrowserConfig(headless=True, verbose=False)) as crawler:
        for start in urls:
            start = normalize_url(start)
            if not start: continue
            host = (urlparse(start).hostname or "").lower().removeprefix("www.")
            queue = deque([(start, 0)])
            seen: set[str] = set()
            while queue and len(seen) < max_pages:
                current, depth = queue.popleft()
                if current in seen: continue
                seen.add(current)
                try:
                    response = await crawler.arun(url=current, config=CrawlerRunConfig(word_count_threshold=1, page_timeout=30000))
                    if not getattr(response, "success", False):
                        if verbose: print(f"[skip] {current}: {getattr(response, 'error_message', 'crawl failed')}", file=sys.stderr)
                        continue
                    html = getattr(response, "html", "") or ""
                    markdown = getattr(response, "markdown", "") or ""
                    found = extract_emails(html + "\\n" + markdown)
                    page_path = urlparse(current).path or "/"
                    for email in found: results[host][email].add(page_path)
                    if verbose: print(f"[ok] {current} — {len(found)} email(s)", file=sys.stderr)
                    if depth < max_depth:
                        from bs4 import BeautifulSoup
                        soup = BeautifulSoup(html, "html.parser")
                        for a in soup.find_all("a", href=True):
                            nxt = normalize_url(urljoin(current, a["href"]))
                            parsed = urlparse(nxt)
                            nxt_host = (parsed.hostname or "").lower().removeprefix("www.")
                            if nxt_host == host and nxt not in seen and is_relevant(nxt, patterns):
                                queue.append((nxt, depth + 1))
                except Exception as exc:
                    if verbose: print(f"[error] {current}: {exc}", file=sys.stderr)
    return results

def format_results(results: dict) -> str:
    total = sum(len(v) for v in results.values())
    lines = [f"Found {total} unique email(s) across {len(results)} domain(s)"]
    for domain in sorted(results):
        lines += ["", f"## {domain}"]
        for email, paths in sorted(results[domain].items()):
            lines += [f"  • {email}", f"    Found on: {', '.join(sorted(paths))}"]
    return "\\n".join(lines)

async def main_async(args):
    if args.from_file:
        content = Path(args.from_file).read_text(encoding="utf-8", errors="ignore")
        results = {"local-file": {e: {args.from_file} for e in extract_emails(content)}}
    else:
        results = await crawl(args.urls, args.max_depth, args.max_pages, args.verbose)
    summary = {"summary": {"domains_crawled": len(results), "total_unique_emails": sum(len(v) for v in results.values())},
      "emails_by_domain": {d: {"emails": {e: sorted(paths) for e, paths in sorted(items.items())}, "count": len(items)} for d, items in sorted(results.items())}}
    output = json.dumps(summary, indent=2) if args.json else format_results(results)
    if args.output: Path(args.output).write_text(output + "\\n", encoding="utf-8")
    if not args.quiet or args.output: print(output)
    elif args.quiet:
        for domain in sorted(results):
            for email in sorted(results[domain]): print(email)

def parse_args():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("urls", nargs="*", help="Website URLs to crawl")
    p.add_argument("-o", "--output")
    p.add_argument("-j", "--json", action="store_true")
    p.add_argument("-q", "--quiet", action="store_true")
    p.add_argument("--max-depth", type=int, default=2)
    p.add_argument("--max-pages", type=int, default=25)
    p.add_argument("--from-file")
    p.add_argument("-v", "--verbose", action="store_true")
    args = p.parse_args()
    if not args.from_file and not args.urls: p.error("provide one or more URLs or --from-file")
    return args

if __name__ == "__main__": asyncio.run(main_async(parse_args()))
