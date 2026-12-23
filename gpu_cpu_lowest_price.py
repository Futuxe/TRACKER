import os
import re
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup
from pushbullet import Pushbullet


PUSHBULLET_TOKEN = os.environ.get("PUSHBULLET_TOKEN")
if not PUSHBULLET_TOKEN:
    raise RuntimeError("Set the PUSHBULLET_TOKEN environment variable.")

pb = Pushbullet(PUSHBULLET_TOKEN)

GPU_MODELS = [
    "RX 7600 XT",
    "RX 7700 XT",
    "RX 7800 XT",
    "RX 7900 XT",
    "RX 7900 XTX",
    "RX 8000",
    "RX 8900",
    "RX 9000",
    "RTX 4080",
    "RTX 4080 SUPER",
    "RTX 4090",
    "RTX 5090",
]

CPU_MODELS = [
    "Ryzen 5 5600",
    "Ryzen 7 5700",
    "Ryzen 7 7700",
    "Ryzen 9",
    "Ryzen 8000",
    "Ryzen 9000",
]

# These are the category URLs you provided. They are used for GPUs.
GPU_URLS = {
    "morele": "https://www.morele.net/kategoria/karty-graficzne-12/",
    "x-kom": "https://www.x-kom.pl/g-2/c/14-karty-graficzne.html",
    "proline": "https://proline.pl/?fn=Karty+graficzne",
    "komputronik": "https://www.komputronik.pl/category/4054/karty-graficzne.html",
    "amazon.pl": "https://www.amazon.pl/s?k=GPU",
}

# Add CPU category or search URLs for the stores you want to check.
# Leave empty until you have suitable URLs; GPU category pages won't find CPUs.
CPU_URLS = {
    # "morele": "PASTE_CPU_CATEGORY_OR_SEARCH_URL_HERE",
    # "x-kom": "PASTE_CPU_CATEGORY_OR_SEARCH_URL_HERE",
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; PriceChecker/1.0)"
}

# Matches common Polish price formats, e.g. "1 299,99 zł" or "1299.99 PLN".
PRICE_PATTERN = re.compile(
    r"(?<!\w)(\d[\d\s\u00a0]*(?:[,.]\d{1,2})?)\s*(?:zł|PLN)\b",
    re.IGNORECASE,
)


def extract_prices(text):
    """Return prices found in a text fragment."""
    prices = []

    for match in PRICE_PATTERN.finditer(text):
        raw_price = match.group(1)
        normalized = raw_price.replace(" ", "").replace("\u00a0", "").replace(",", ".")

        try:
            prices.append(float(normalized))
        except ValueError:
            continue

    return prices


def find_model_prices(model, store, url):
    """Look for prices in page text close to a model name."""
    results = []

    try:
        response = requests.get(url, headers=HEADERS, timeout=20)
        response.raise_for_status()
    except requests.RequestException as error:
        print(f"Could not fetch {store} ({url}): {error}")
        return results

    soup = BeautifulSoup(response.text, "html.parser")

    # Check text blocks containing the model, then inspect nearby text for prices.
    for element in soup.find_all(string=re.compile(re.escape(model), re.IGNORECASE)):
        parent = element.parent

        for _ in range(4):
            if parent is None:
                break

            nearby_text = parent.get_text(" ", strip=True)
            if model.lower() in nearby_text.lower():
                prices = extract_prices(nearby_text)
                if prices:
                    results.extend(
                        {"model": model, "price": price, "store": store, "url": url}
                        for price in prices
                    )
                    break

            parent = parent.parent

    return results


def find_lowest_prices(models, urls):
    """Find the lowest detected price for each model across the configured URLs."""
    lowest = {}

    for store, url in urls.items():
        if not url or "PASTE_" in url:
            continue

        for model in models:
            matches = find_model_prices(model, store, url)

            for result in matches:
                current = lowest.get(model)
                if current is None or result["price"] < current["price"]:
                    lowest[model] = result

    return lowest


def main():
    gpu_lowest = find_lowest_prices(GPU_MODELS, GPU_URLS)
    cpu_lowest = find_lowest_prices(CPU_MODELS, CPU_URLS)
    all_lowest = {**gpu_lowest, **cpu_lowest}

    if not all_lowest:
        pb.push_note(
            "Price Checker",
            "No prices were detected. Check the configured URLs and retailer pages.",
        )
        print("No prices were detected.")
        return

    lines = []
    for model, result in sorted(all_lowest.items()):
        host = urlparse(result["url"]).netloc
        lines.append(
            f"{model}: {result['price']:.2f} zł ({result['store']}, {host})\n"
            f"{result['url']}"
        )

    message = "\n\n".join(lines)
    pb.push_note("Lowest detected prices", message)
    print(message)


if __name__ == "__main__":
    main()
