import requests
from bs4 import BeautifulSoup
from pushbullet import Pushbullet
import os

PUSHBULLET_TOKEN = os.environ.get("PUSHBULLET_TOKEN")
pb = Pushbullet(PUSHBULLET_TOKEN)

GPU_MODELE = {
    "AMD": ["RX 7600 XT", "RX 7700 XT", "RX 7800 XT", "RX 7900 XT", "RX 7900 XTX", "RX 8000", "RX 8900", "RX 9000"],
    "NVIDIA": ["RTX 4080", "RTX 4080 SUPER", "RTX 4090", "RTX 5090"]
}
CPU_MODELE = ["Ryzen 5 5600", "Ryzen 7 5700", "Ryzen 7 7700", "Ryzen 9", "Ryzen 8000", "Ryzen 9000"]

SKLEPY = {
    "morele": "https://www.morele.net/kategoria/karty-graficzne-12/",
    "xkom": "https://www.x-kom.pl/g-2/c/14-karty-graficzne.html",
    "proline": "https://proline.pl/?fn=Karty+graficzne",
    "komputronik": "https://www.komputronik.pl/category/4054/karty-graficzne.html",
    "amazon": "https://www.amazon.pl/s?k=GPU"
}

HEADERS = {"User-Agent": "Mozilla/5.0"}

def znajdz_najtansze(model_lista, url):
    najtansze = {}
    try:
        res = requests.get(url, headers=HEADERS, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")
        text = soup.get_text().lower()
        for model in model_lista:
            if model.lower() in text:
                if model not in najtansze:
                    najtansze[model] = {"cena": float("inf"), "sklep": ""}
                for word in soup.find_all(text=True):
                    if model.lower() in word.lower():
                        parent = word.parent
                        cena_text = parent.get_text()
                        for frag in cena_text.split():
                            frag = frag.replace(",", ".").replace("zł", "").replace("PLN", "")
                            try:
                                cena = float(frag)
                                if cena < najtansze[model]["cena"]:
                                    najtansze[model]["cena"] = cena
                                    najtansze[model]["sklep"] = url.split("//")[1].split("/")[0]
                            except:
                                continue
    except Exception as e:
        print(f"Błąd podczas przetwarzania {url}: {e}")
    return najtansze

def main():
    info = ""
    for sklep, url in SKLEPY.items():
        gpu_models = GPU_MODELE["AMD"] + GPU_MODELE["NVIDIA"]
        gpu_najtansze = znajdz_najtansze(gpu_models, url)
        cpu_najtansze = znajdz_najtansze(CPU_MODELE, url)

        for model, dane in {**gpu_najtansze, **cpu_najtansze}.items():
            if dane["cena"] != float("inf"):
                info += f"{model}: {dane['cena']} zł ({dane['sklep']})\\n"

    if info:
        pb.push_note("💸 Najniższe ceny sprzętu", info.strip())
    else:
        pb.push_note("ℹ️ Brak danych", "Nie znaleziono sprzętu.")

if __name__ == "__main__":
    main()