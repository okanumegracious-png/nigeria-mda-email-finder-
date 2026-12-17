#!/usr/bin/env python3
"""Crawl every website in the normalized MDA CSV and export an XLSX report."""
import argparse, asyncio, csv
from pathlib import Path
from urllib.parse import urlparse
from openpyxl import Workbook
from find_emails import crawl, normalize_url

async def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input",default="input/mdas_with_urls.csv")
    p.add_argument("--output",default="output/mda_emails.xlsx")
    p.add_argument("--max-depth",type=int,default=2)
    p.add_argument("--max-pages",type=int,default=25)
    p.add_argument("--verbose",action="store_true")
    a=p.parse_args()
    with open(a.input,encoding="utf-8-sig",newline="") as f:
        rows=list(csv.DictReader(f))
    entries=[(r["Organization/Ministries"],normalize_url(r["Website"])) for r in rows if r.get("Website")]
    by_url={}
    for name,url in entries: by_url.setdefault(url,[]).append(name)
    found=await crawl(list(by_url),a.max_depth,a.max_pages,a.verbose)
    wb=Workbook(); ws=wb.active; ws.title="MDA Email Results"
    ws.append(["MDA / Organization","Website","Email","Found on page","Status"])
    for url,names in by_url.items():
        domain=(urlparse(url).hostname or "").lower().removeprefix("www.")
        emails=found.get(domain,{})
        for name in names:
            if emails:
                for email,paths in sorted(emails.items()):
                    for path in sorted(paths): ws.append([name,url,email,path,"Found on website"])
            else: ws.append([name,url,"","","No email confirmed by crawler"])
    ws.freeze_panes="A2"; ws.auto_filter.ref=ws.dimensions
    Path(a.output).parent.mkdir(parents=True,exist_ok=True); wb.save(a.output)
    print(f"Processed {len(entries)} MDA rows across {len(by_url)} unique URLs. Saved {a.output}")

if __name__=="__main__": asyncio.run(main())
