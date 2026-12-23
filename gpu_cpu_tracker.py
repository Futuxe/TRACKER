import os
import re
from urllib.parse import quote_plus

import requests
from bs4 import BeautifulSoup


PUSHBULLET_TOKEN = os.environ.get("PUSHBULLET_TOKEN")
if not PUSHBULLET_TOKEN:
    raise RuntimeError("Set the PUSHBULLET_TOKEN environment variable.")

MAX_CENA_GPU = 900
MAX_CENA_CPU = 700

MIN_GPU_AMD = 7600
MIN_GPU_NVIDIA = 4080
MIN_CPU_RYZEN = 7700

SEARCH_TERMS = {
    "GPU": ["radeon rx", "geforce rtx"],
    "CPU": ["ryzen"],
}

MORELE_SEARCH_URL = "https://www.morele.net/wyszukiwarka/?q={query}"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; PriceChecker/1.0)"
}

PRICE_PATTERN = re.compile(
    r"(\d[\d\s\u00a0]*(?:[,.]\d{1,2})?)\s*(?:zł|PLN)",
    re.IGNORECASE,
)

session = requests.Session()
session.headers.update(HEADERS)


def send_push(title, body):
    response = requests.post(
        "https://api.pushbullet.com/v2/pushes",
        json={"type": "note", "title": title, "body": body},
        headers={"Access-Token": PUSHBULLET_TOKEN},
        timeout=20,
    )
    response.raise_for_status()


def extract_price(text):
    match = PRICE_PATTERN.search(text)
    if not match:
        return None

    value = match.group(1)
    value = value.replace(" ", "").replace("\u00a0", "").replace(",", ".")

    try:
        return float(value)
    except ValueError:
        return None


def get_model_numbers(name):
    name = name.upper()

    amd_match = re.search(r"\bRX\s*(\d{4})\b", name)
    nvidia_match = re.search(r"\bRTX\s*(\d{4})\b", name)
    cpu_match = re.search(r"\bRYZEN\s*\d\s*(\d{4})\b", name)

    return amd_match, nvidia_match, cpu_match


def is_matching_gpu(name, price):
    amd_match, nvidia_match, _ = get_model_numbers(name)

    if amd_match and int(amd_match.group(1)) >= MIN_GPU_AMD:
        return price <= MAX_CENA_GPU

    if nvidia_match and int(nvidia_match.group(1)) >= MIN_GPU_NVIDIA:
        return price <= MAX_CENA_GPU

    return False


def is_matching_cpu(name, price):
    _, _, cpu_match = get_model_numbers(name)

    return (
        cpu_match is not None
        and int(cpu_match.group(1)) >= MIN_CPU_RYZEN
        and price <= MAX_CENA_CPU
    )


def check_morele(search_term, product_type):
    query = quote_plus(search_term)
    url = MORELE_SEARCH_URL.format(query=query)

    try:
        response = session.get(url, timeout=20)
        response.raise_for_status()
    except requests.RequestException as error:
        print(f"Could not fetch Morele results for {search_term!r}: {error}")
        return

    soup = BeautifulSoup(response.text, "html.parser")
    products = soup.select("div.cat-product-card")

    if not products:
        print(
            f"No product cards found for {search_term!r}. "
            "Morele's page structure may have changed."
        )
        return

    for product in products:
        name_element = product.select_one("a.cat-product-name")
        price_element = product.select_one("span.price")

        if not name_element or not price_element:
            continue

        name = name_element.get_text(" ", strip=True)
        price = extract_price(price_element.get_text(" ", strip=True))

        if price is None:
            continue

        if product_type == "GPU" and is_matching_gpu(name, price):
            send_push("GPU found", f"{name} — {price:.2f} zł (Morele)")
            print(f"GPU match: {name} — {price:.2f} zł")

        elif product_type == "CPU" and is_matching_cpu(name, price):
            send_push("CPU found", f"{name} — {price:.2f} zł (Morele)")
            print(f"CPU match: {name} — {price:.2f} zł")


def main():
    for product_type, search_terms in SEARCH_TERMS.items():
        for search_term in search_terms:
            check_morele(search_term, product_type)


if __name__ == "__main__":
    main()
