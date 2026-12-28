#!/usr/bin/env python3
"""Pobiera zdjęcia z Wikipedii/Commons, sprawdza licencję i zapisuje WebP oraz kredyty."""
import html
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from io import BytesIO
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / "scripts" / "nature-catalog.json").read_text())
OUT = ROOT / "assets" / "nature"
OUT.mkdir(parents=True, exist_ok=True)
UA = "SkarbyWiedzy/1.0 (educational quiz; https://github.com/Scisek/gra-edukacyjna)"
OK_LICENSE = re.compile(r"^(cc0|cc by|cc-by|public domain|pd|cc by-sa|cc-by-sa)", re.I)
BAD_LICENSE = re.compile(r"\b(nc|nd|fair use|copyright)\b", re.I)
BAD_FILE = re.compile(r"(^|[^a-z])(map|range map|distribution|logo|icon|diagram|drawing|illustration|stamp|coin|svg|skeleton|skull)([^a-z]|$)", re.I)

WIKI = {
    "pies": "Dog", "kot": "Cat", "kon": "Horse", "krowa": "Cattle", "swinia": "Domestic pig",
    "kura": "Chicken", "kaczka": "Mallard", "ges": "Greylag goose", "owca": "Sheep", "koza": "Goat",
    "krolik": "European rabbit", "mysz": "House mouse", "jez": "European hedgehog",
    "wiewiorka": "Red squirrel", "bocian": "White stork", "wrobel": "House sparrow",
    "golab": "Rock dove", "labedz": "Mute swan", "lis": "Red fox", "wilk": "Wolf",
    "niedzwiedz": "Brown bear", "zajac": "European hare", "sarna": "Roe deer", "dzik": "Wild boar",
    "zaba": "Common frog", "pszczola": "Western honey bee", "biedronka": "Coccinella septempunctata",
    "jelen": "Red deer", "zubr": "European bison", "los": "Moose", "bobr": "Eurasian beaver",
    "wydra": "Eurasian otter", "borsuk": "European badger", "rys": "Eurasian lynx",
    "nietoperz": "Common pipistrelle", "kret": "European mole", "jaszczurka": "Sand lizard",
    "zaskroniec": "Grass snake", "zmija": "Vipera berus", "karp": "Common carp",
    "szczupak": "Northern pike", "czapla": "Grey heron", "zuraw": "Common crane",
    "dzieciol": "Great spotted woodpecker", "sroka": "Eurasian magpie", "wrona": "Hooded crow",
    "sikora": "Great tit", "jaskolka": "Barn swallow", "kukulka": "Common cuckoo",
    "puszczyk": "Tawny owl", "slimak": "Helix pomatia", "mrowka": "Red wood ant",
    "wazka": "Emperor dragonfly", "ropucha": "Common toad", "lew": "Lion", "tygrys": "Tiger",
    "slon": "African bush elephant", "zyrafa": "Giraffe", "zebra": "Plains zebra",
    "hipopotam": "Hippopotamus", "nosorozec": "White rhinoceros", "wielblad": "Dromedary",
    "kangur": "Red kangaroo", "koala": "Koala", "panda": "Giant panda", "goryl": "Western gorilla",
    "szympans": "Chimpanzee", "pingwin": "Emperor penguin", "delfin": "Common bottlenose dolphin",
    "rekin": "Great white shark", "wieloryb": "Humpback whale", "krokodyl": "Nile crocodile",
    "flaming": "Greater flamingo", "strus": "Common ostrich", "paw": "Indian peafowl",
    "papuga": "Blue-and-yellow macaw", "lama": "Llama", "foka": "Harbor seal", "orka": "Orca",
    "zolw": "Hermann's tortoise", "kameleon": "Common chameleon", "mors": "Walrus",
    "gepard": "Cheetah", "lampart": "Leopard", "jaguar": "Jaguar", "puma": "Cougar",
    "hiena": "Spotted hyena", "surykatka": "Meerkat", "leniwiec": "Brown-throated sloth",
    "pancernik": "Nine-banded armadillo", "mrowkojad": "Giant anteater",
    "tapir": "South American tapir", "okapi": "Okapi", "kapibara": "Capybara",
    "dziobak": "Platypus", "kolczatka": "Short-beaked echidna", "aksolotl": "Axolotl",
    "tukan": "Toco toucan", "albatros": "Wandering albatross", "pelikan": "Great white pelican",
    "renifer": "Reindeer", "daniel": "Fallow deer", "kozica": "Chamois",
    "zbik": "European wildcat", "osmiornica": "Common octopus", "konik-morski": "Hippocampus kuda",
    "meduza": "Aurelia aurita", "krab": "Carcinus maenas",
    "dab": "Quercus robur", "sosna": "Pinus sylvestris", "swierk": "Picea abies",
    "brzoza": "Betula pendula", "jablko": "Apple", "gruszka": "Pear", "marchew": "Carrot",
    "ziemniak": "Potato", "pomidor": "Tomato", "roza": "Rose", "tulipan": "Tulip",
    "slonecznik": "Common sunflower", "stokrotka": "Bellis perennis", "truskawka": "Strawberry",
    "malina": "Raspberry", "cebula": "Onion", "kapusta": "Cabbage", "pszenica": "Wheat",
    "kukurydza": "Maize", "mniszek": "Taraxacum officinale", "koniczyna": "Trifolium pratense",
    "kasztanowiec": "Aesculus hippocastanum", "ogorek": "Cucumber", "salata": "Lettuce",
    "buk": "Fagus sylvatica", "klon": "Acer platanoides", "lipa": "Tilia cordata",
    "jesion": "Fraxinus excelsior", "wierzba": "Salix alba", "jodla": "Abies alba",
    "modrzew": "Larix decidua", "mak": "Papaver rhoeas", "fiolek": "Viola odorata",
    "narcyz": "Narcissus pseudonarcissus", "lawenda": "Lavandula angustifolia",
    "papryka": "Bell pepper", "burak": "Beetroot", "dynia": "Pumpkin", "groch": "Pea",
    "fasola": "Phaseolus vulgaris", "wisnia": "Sour cherry", "sliwka": "Plum",
    "porzeczka": "Redcurrant", "agrest": "Gooseberry", "czosnek": "Garlic",
    "pietruszka": "Parsley", "palma": "Coconut", "kaktus": "Saguaro", "bambus": "Bamboo",
    "baobab": "Adansonia digitata", "sekwoja": "Sequoia sempervirens", "oliwka": "Olive",
    "cytryna": "Lemon", "pomarancza": "Orange (fruit)", "banan": "Banana", "ananas": "Pineapple",
    "mango": "Mango", "kokos": "Coconut", "herbata": "Camellia sinensis", "kawa": "Coffea arabica",
    "ryz": "Rice", "orchidea": "Phalaenopsis", "lotos": "Nelumbo nucifera", "magnolia": "Magnolia",
    "milorzab": "Ginkgo biloba", "bawelna": "Cotton", "jarzebina": "Sorbus aucuparia",
    "olsza": "Alnus glutinosa", "grab": "Carpinus betulus", "cis": "Taxus baccata",
    "jalowiec": "Juniperus communis", "wrzos": "Calluna vulgaris", "konwalia": "Lily of the valley",
    "przebisnieg": "Galanthus nivalis", "krokus": "Crocus vernus", "irys": "Iris germanica",
    "piwonia": "Peony", "dalia": "Dahlia", "aksamitka": "Tagetes", "brokul": "Broccoli",
    "kalafior": "Cauliflower", "awokado": "Avocado", "kiwi": "Kiwifruit", "granat": "Pomegranate",
    "figa": "Ficus carica", "morela": "Apricot", "brzoskwinia": "Peach", "czeresnia": "Cherry",
    "topola": "Populus nigra", "wiaz": "Ulmus laevis", "jawor": "Acer pseudoplatanus",
    "robinia": "Robinia pseudoacacia", "platan": "Platanus × hispanica",
    "cyprys": "Cupressus sempervirens", "tuja": "Thuja occidentalis", "leszczyna": "Corylus avellana",
    "orzech": "Juglans regia", "osika": "Populus tremula", "daglezja": "Pseudotsuga menziesii",
    "limba": "Pinus cembra", "glog": "Crataegus monogyna", "bez-czarny": "Sambucus nigra",
    "eukaliptus": "Eucalyptus globulus", "sekwojadendron": "Sequoiadendron giganteum",
    "cedr": "Cedrus libani", "morwa": "Morus alba", "gozdzik": "Dianthus caryophyllus",
    "lilia": "Lilium candidum", "chryzantema": "Chrysanthemum", "hiacynt": "Hyacinthus orientalis",
    "bratki": "Viola tricolor", "niezapominajka": "Myosotis sylvatica",
    "rumianek": "Matricaria chamomilla", "chaber": "Centaurea cyanus", "malwa": "Alcea rosea",
    "nasturcja": "Tropaeolum majus", "hortensja": "Hydrangea macrophylla", "bez": "Syringa vulgaris",
    "forsycja": "Forsythia", "nagietek": "Calendula officinalis", "mieczyk": "Gladiolus",
    "grzybien": "Nymphaea alba", "sasanka": "Pulsatilla", "kaczeniec": "Caltha palustris",
    "pelargonia": "Pelargonium", "wrzosiec": "Erica carnea", "por": "Leek", "seler": "Celeriac",
    "rzodkiewka": "Radish", "cukinia": "Zucchini", "baklazan": "Eggplant", "kalarepa": "Kohlrabi",
    "brukselka": "Brussels sprout", "szparagi": "Asparagus", "batat": "Sweet potato",
    "chrzan": "Horseradish", "szczypiorek": "Chives", "bob": "Vicia faba",
    "kapusta-czerwona": "Red cabbage", "jarmuz": "Kale", "rabarbar": "Rhubarb",
    "pasternak": "Parsnip", "rzepa": "Turnip", "szpinak": "Spinach", "rukola": "Eruca vesicaria",
    "koper": "Dill", "dynia-olbrzymia": "Pattypan squash", "winogrono": "Grape",
    "arbuz": "Watermelon", "melon": "Cucumis melo", "borowka": "Vaccinium myrtillus",
    "jezyna": "Blackberry", "grejpfrut": "Grapefruit", "mandarynka": "Mandarin orange",
    "limonka": "Lime (fruit)", "papaja": "Papaya", "poziomka": "Fragaria vesca",
    "porzeczka-czarna": "Blackcurrant", "pigwa": "Quince", "aronia": "Aronia melanocarpa",
    "zurawina": "Cranberry", "brzoskwinia-nekt": "Nectarine", "daktyl": "Date palm",
}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=40) as response:
                return response.read()
        except urllib.error.HTTPError as error:
            if error.code in {429, 503} and attempt < 3:
                time.sleep(2 ** attempt)
                continue
            raise
        except TimeoutError:
            if attempt < 3:
                time.sleep(2 ** attempt)
                continue
            raise
    raise RuntimeError(url)


def text(value):
    value = html.unescape(re.sub(r"<[^>]+>", " ", value or ""))
    return re.sub(r"\s+", " ", value).strip()


def file_from_url(source):
    if not source or "/wikipedia/commons/" not in source:
        return None
    path = urllib.parse.unquote(source.split("?")[0])
    if "/thumb/" in path:
        parts = path.split("/thumb/")[-1].split("/")
        name = parts[2] if len(parts) >= 3 else ""
    else:
        name = path.split("/")[-1]
    if not name or name.lower().endswith(".svg") or BAD_FILE.search(name):
        return None
    return name.replace("_", " ")


def wiki_image(title):
    url = "https://en.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(title.replace(" ", "_"))
    data = json.loads(get(url))
    source = (data.get("originalimage") or {}).get("source") or ""
    return file_from_url(source)


def wiki_images(title):
    query = urllib.parse.urlencode({
        "action": "query",
        "titles": title,
        "prop": "images",
        "imlimit": "30",
        "format": "json",
    })
    data = json.loads(get("https://en.wikipedia.org/w/api.php?" + query))
    page = next(iter(data.get("query", {}).get("pages", {}).values()), {})
    names = []
    for image in page.get("images") or []:
        name = image.get("title", "").removeprefix("File:")
        if name and not name.lower().endswith(".svg") and not BAD_FILE.search(name):
            names.append(name)
    return names


def commons(filename):
    query = urllib.parse.urlencode({
        "action": "query",
        "titles": "File:" + filename,
        "prop": "imageinfo",
        "iiprop": "url|mime|extmetadata|user",
        "iiurlwidth": "800",
        "format": "json",
    })
    data = json.loads(get("https://commons.wikimedia.org/w/api.php?" + query))
    page = next(iter(data.get("query", {}).get("pages", {}).values()), {})
    info = (page.get("imageinfo") or [None])[0]
    if not info:
        return None
    meta = info.get("extmetadata") or {}
    license_name = text(meta.get("LicenseShortName", {}).get("value"))
    if not license_name or BAD_LICENSE.search(license_name) or not OK_LICENSE.search(license_name):
        return None
    mime = info.get("mime") or ""
    if mime not in {"image/jpeg", "image/png", "image/webp"}:
        return None
    artist = text(meta.get("Artist", {}).get("value")) or text(meta.get("Attribution", {}).get("value")) or info.get("user") or "autor nieznany"
    return {
        "file": filename,
        "thumb": info.get("thumburl") or info.get("url"),
        "page": "https://commons.wikimedia.org/wiki/File:" + urllib.parse.quote(filename.replace(" ", "_")),
        "license": license_name,
        "licenseUrl": text(meta.get("LicenseUrl", {}).get("value")),
        "author": artist[:180],
    }


def save_webp(raw, dest):
    image = Image.open(BytesIO(raw))
    image = image.convert("RGB")
    image.thumbnail((720, 720))
    image.save(dest, "WEBP", quality=74, method=6)


def main():
    credits = {}
    credit_path = ROOT / "scripts" / "nature-credits.json"
    if credit_path.exists():
        credits = json.loads(credit_path.read_text())
    failed = []
    for index, item in enumerate(CATALOG, start=1):
        dest = OUT / f"{item['id']}.webp"
        if dest.exists() and item["id"] in credits:
            continue
        title = WIKI.get(item["id"]) or item["latin"]
        try:
            candidates = []
            lead = wiki_image(title)
            if lead:
                candidates.append(lead)
            candidates.extend(name for name in wiki_images(title) if name not in candidates)
            info = None
            for filename in candidates:
                info = commons(filename)
                if info:
                    break
            if not info:
                failed.append((item["id"], title, "brak wolnego zdjęcia"))
                print(f"FAIL {item['id']} {title}")
                continue
            raw = get(info["thumb"])
            save_webp(raw, dest)
            credits[item["id"]] = {
                "name": item["name"],
                "author": info["author"],
                "license": info["license"],
                "licenseUrl": info["licenseUrl"],
                "source": info["page"],
                "file": info["file"],
                "change": "przeskalowane i zapisane jako WebP",
            }
            print(f"OK {index}/{len(CATALOG)} {item['id']} {info['license']} {dest.stat().st_size}")
        except Exception as error:
            failed.append((item["id"], title, str(error)))
            print(f"ERR {item['id']} {error}")
        time.sleep(0.12)
    credit_path.write_text(json.dumps(credits, ensure_ascii=False, indent=2) + "\n")
    print("credits", len(credits), "failed", len(failed))
    for row in failed:
        print(" ", row)


if __name__ == "__main__":
    main()
