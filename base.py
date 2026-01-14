import requests, time, json
from bs4 import BeautifulSoup

BASE = "https://curtisanddunne.com"

COLLECTIONS = {
    "Clothing": {
        "Jackets & Coats": "/collections/jackets-coats",
        "Knitwear": "/collections/knitwear",
        "Shirts": "/collections/shirts",
        "Polo Shirts": "/collections/polo-shirts",
        "T-Shirts": "/collections/t-shirts",
        "Trousers & Chinos": "/collections/trousers",
        "Jeans": "/collections/jeans",
        "Shorts & Swimwear": "/collections/shorts"
    },
    "Footwear": {
        "Shoes & Trainers": "/collections/footwear"
    },
    "Accessories": {
        "Belts": "/collections/belts",
        "Hats & Caps": "/collections/hats",
        "Wallets": "/collections/wallets",
        "Socks & Underwear": "/collections/socks"
    }
}

def scrape_collection(path):
    products = []
    page = 1

    while True:
        url = f"{BASE}{path}?page={page}"
        r = requests.get(url)
        soup = BeautifulSoup(r.text, "html.parser")

        links = [
            BASE + a["href"]
            for a in soup.select("a.full-unstyled-link")
            if "/products/" in a.get("href", "")
        ]

        if not links:
            break

        products.extend(set(links))
        page += 1
        time.sleep(1)

    return products

def scrape_product(url, category, subcategory):
    soup = BeautifulSoup(requests.get(url).text, "html.parser")

    def grab(sel):
        el = soup.select_one(sel)
        return el.text.strip() if el else None

    return {
        "category": category,
        "subcategory": subcategory,
        "name": grab("h1"),
        "brand": grab(".product__vendor"),
        "price": grab(".price-item--regular"),
        "url": url
    }

catalog = []

for cat, subs in COLLECTIONS.items():
    for sub, path in subs.items():
        print(f"Scraping {cat} → {sub}")
        links = scrape_collection(path)

        for link in links:
            try:
                catalog.append(scrape_product(link, cat, sub))
            except:
                pass

with open("curtis_and_dunne_full_kb.json", "w", encoding="utf-8") as f:
    json.dump(catalog, f, indent=2, ensure_ascii=False)
