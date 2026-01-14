#!/usr/bin/env python3
"""
Reads product CSVs and products.txt and writes a structured kb_products.json
Fields: id, name, price, url, description, images, variants
"""
import os
import glob
import json
import re
import pandas as pd
from urllib.parse import urljoin

OUT_FILE = "kb_products.json"
CSV_GLOB = "products*.csv"
TXT_FILE = "products.txt"

def find_columns(df):
    cols = {c.lower(): c for c in df.columns}
    name_col = None
    url_col = None
    price_col = None
    desc_col = None
    for candidate in ["product_name", "title", "name", "product"]:
        if candidate in cols:
            name_col = cols[candidate]; break
    for candidate in ["product_url", "url", "link", "productlink", "product_link"]:
        if candidate in cols:
            url_col = cols[candidate]; break
    for candidate in ["price", "amount", "product_price"]:
        if candidate in cols:
            price_col = cols[candidate]; break
    for candidate in ["description", "desc", "short_description"]:
        if candidate in cols:
            desc_col = cols[candidate]; break
    return name_col, url_col, price_col, desc_col


def normalize_url(u, base="https://curtisanddunne.com"):
    if not u or not isinstance(u, str):
        return ""
    u = u.strip()
    if u.startswith("//"):
        return "https:" + u
    if u.startswith("/"):
        return urljoin(base, u)
    if u.startswith("http://") or u.startswith("https://"):
        return u
    return urljoin(base, u)


def extract_urls_from_text(text):
    if not text: return []
    urls = re.findall(r'https?://[^,\s)"\']+', text)
    return urls


def main():
    products = []
    seen = set()

    # Read CSVs
    files = glob.glob(CSV_GLOB)
    for f in files:
        try:
            df = pd.read_csv(f, dtype=str).fillna("")
        except Exception:
            continue
        name_col, url_col, price_col, desc_col = find_columns(df)
        for _, r in df.iterrows():
            url = r[url_col] if url_col and r.get(url_col) else ""
            url = normalize_url(url)
            if not url:
                # try to find any http in row data
                row_text = " ".join([str(x) for x in r.values if x])
                ufound = extract_urls_from_text(row_text)
                url = normalize_url(ufound[0]) if ufound else ""
            if url and url in seen:
                continue
            name = r[name_col] if name_col and r.get(name_col) else r.get('title','') or r.get('name','') or ''
            price = r[price_col] if price_col and r.get(price_col) else ''
            desc = r[desc_col] if desc_col and r.get(desc_col) else ''
            item = {
                'id': url or (name[:40] if name else ''),
                'name': str(name).strip(),
                'price': str(price).strip(),
                'url': url,
                'description': str(desc).strip(),
                'images': [],
                'variants': []
            }
            if item['url']:
                seen.add(item['url'])
            products.append(item)

    # Read products.txt for standalone URLs or lines
    if os.path.exists(TXT_FILE):
        with open(TXT_FILE, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line: continue
                # lines may contain comma-separated urls
                parts = [p.strip() for p in line.split(',') if p.strip()]
                for p in parts:
                    urls = extract_urls_from_text(p)
                    if urls:
                        for u in urls:
                            u = normalize_url(u)
                            if not u or u in seen: continue
                            products.append({'id': u, 'name': '', 'price': '', 'url': u, 'description': '', 'images': [], 'variants': []})
                            seen.add(u)
                    else:
                        # maybe plain text product name
                        if p and p not in seen:
                            products.append({'id': p[:40], 'name': p, 'price': '', 'url': '', 'description': '', 'images': [], 'variants': []})
                            seen.add(p)

    # Dedupe by url or id
    out = []
    seen_ids = set()
    for it in products:
        key = it.get('url') or it.get('id')
        if not key or key in seen_ids:
            continue
        seen_ids.add(key)
        out.append(it)

    with open(OUT_FILE, 'w', encoding='utf-8') as fo:
        json.dump({'generated_at': pd.Timestamp.now().isoformat(), 'products': out}, fo, ensure_ascii=False, indent=2)

    print(f"✅ Wrote {len(out)} products to {OUT_FILE}")

if __name__ == '__main__':
    main()
