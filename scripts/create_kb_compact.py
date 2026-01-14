import json
import os

IN_FILE = 'kb_products.json'
OUT_FILE = 'kb_products_small.json'

if not os.path.exists(IN_FILE):
    print(f'Input file {IN_FILE} not found.')
    raise SystemExit(1)

with open(IN_FILE, 'r', encoding='utf-8') as f:
    data = json.load(f)

# handle both list or dict{products:[]}
products = data.get('products') if isinstance(data, dict) else data

compact = []
seen = set()
for item in products:
    if not isinstance(item, dict):
        continue
    # extract fields
    name = (item.get('name') or item.get('title') or item.get('product_name') or '').strip()
    if not name:
        continue
    # avoid duplicates by name
    key = name.lower()
    if key in seen:
        continue
    seen.add(key)
    url = (item.get('url') or item.get('link') or item.get('product_url') or '').strip()
    price = (item.get('price') or item.get('product_price') or '')
    sizes = item.get('sizes') or item.get('variants') or item.get('available_sizes') or ''
    desc = (item.get('description') or item.get('short_description') or '')
    # try to shorten sizes to string
    if isinstance(sizes, list):
        sizes = ','.join(str(s) for s in sizes)
    # compact keys: i=id, n=name, u=url, p=price, s=sizes, d=desc
    compact.append({
        'i': item.get('id') or item.get('product_id') or '',
        'n': name,
        'u': url,
        'p': price,
        's': sizes,
        'd': desc[:120] if isinstance(desc, str) else ''
    })

# write compact file
with open(OUT_FILE, 'w', encoding='utf-8') as f:
    json.dump(compact, f, ensure_ascii=False, separators=(',',':'))

print(f'Wrote {len(compact)} products to {OUT_FILE}')
