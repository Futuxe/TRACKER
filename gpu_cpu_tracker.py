import requests
from bs4 import BeautifulSoup
import re

PUSHBULLET_TOKEN = "TWOJ_PUSHBULLET_TOKEN"
MAX_CENA_GPU = 900
MAX_CENA_CPU = 700

MIN_GPU_AMD = 7600
MIN_GPU_NVIDIA = 4080
MIN_CPU_RYZEN = 7700

frazy = {
    "GPU": ["radeon+rx", "geforce+rtx"],
    "CPU": ["ryzen"]
}

sklepy = {
    "morele": "https://www.morele.net/wyszukiwarka/?q={fraza}"
}

def push(title, body):
    requests.post("https://api.pushbullet.com/v2/pushes",
                  json={"type": "note", "title": title, "body": body},
                  headers={"Access-Token": PUSHBULLET_TOKEN})

def odczytaj_numery_z_nazwy(nazwa):
    amd_match = re.search(r"RX\s*(\d{4})", nazwa.upper())
    nvidia_match = re.search(r"RTX\s*(\d{4})", nazwa.upper())
    cpu_match = re.search(r"RYZEN\s*\d\s*(\d{4})", nazwa.upper())
    return amd_match, nvidia_match, cpu_match

def czy_pasuje_gpu(nazwa, cena):
    amd, nvidia, _ = odczytaj_numery_z_nazwy(nazwa)
    if amd and int(amd.group(1)) >= MIN_GPU_AMD and cena <= MAX_CENA_GPU:
        return True
    if nvidia and int(nvidia.group(1)) >= MIN_GPU_NVIDIA and cena <= MAX_CENA_GPU:
        return True
    return False

def czy_pasuje_cpu(nazwa, cena):
    _, _, cpu = odczytaj_numery_z_nazwy(nazwa)
    if cpu and int(cpu.group(1)) >= MIN_CPU_RYZEN and cena <= MAX_CENA_CPU:
        return True
    return False

def sprawdz_morele(fraza, typ):
    url = sklepy["morele"].format(fraza=fraza)
    headers = {'User-Agent': 'Mozilla/5.0'}
    html = requests.get(url, headers=headers).text
    soup = BeautifulSoup(html, 'html.parser')
    produkty_html = soup.select("div.cat-product-card")

    for p in produkty_html:
        try:
            nazwa = p.find("a", class_="cat-product-name").text.strip()
            cena_text = p.find("span", class_="price").text.strip()
            cena = float(cena_text.replace("zł", "").replace(",", ".").replace(" ", ""))

            if typ == "GPU" and czy_pasuje_gpu(nazwa, cena):
                push("🧨 GPU znaleziona", f"{nazwa} za {cena} zł [Morele]")
            elif typ == "CPU" and czy_pasuje_cpu(nazwa, cena):
                push("⚡ CPU znaleziona", f"{nazwa} za {cena} zł [Morele]")
        except:
            continue

for typ, frazy_lista in frazy.items():
    for fraza in frazy_lista:
        sprawdz_morele(fraza, typ)
