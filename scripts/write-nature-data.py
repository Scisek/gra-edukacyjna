#!/usr/bin/env python3
"""Składa js/data/nature.js i nature-credits.js z katalogu, zdjęć i kredytów."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
catalog = json.loads((ROOT / "scripts" / "nature-catalog.json").read_text())
credits = json.loads((ROOT / "scripts" / "nature-credits.json").read_text())

items = []
for raw in catalog:
    photo = ROOT / "assets" / "nature" / f"{raw['id']}.webp"
    if raw["id"] not in credits or not photo.exists():
        continue
    items.append({
        "id": raw["id"],
        "kind": raw["kind"],
        "module": raw["module"],
        "name": raw["name"],
        "band": raw["band"],
        "group": raw["group"],
        "like": raw.get("like") or "",
        "where": raw["where"],
        "fact": raw["fact"],
        "photo": f"assets/nature/{raw['id']}.webp",
    })

# Pasma pochodzą z katalogu: łatwy pas to wyraźne rasy i gatunki, nie najbardziej oczywiste nazwy.
items.sort(key=lambda item: (item["module"], item["band"], item["name"]))
credit_rows = []
for item in items:
    credit = credits[item["id"]]
    credit_rows.append({
        "id": item["id"],
        "name": item["name"],
        "author": credit["author"],
        "license": credit["license"],
        "source": credit["source"],
        "change": credit["change"],
    })

nature_js = (
    "/* Gatunki do Przyrody. Zdjęcia: assets/nature/, autorzy w nature-credits.js. */\n"
    "export const natureItems = "
    + json.dumps(items, ensure_ascii=False, indent=2)
    + ";\n\n"
    "const byId = new Map(natureItems.map((item) => [item.id, item]));\n"
    "export function natureById(id) {\n"
    "  return byId.get(id) || null;\n"
    "}\n"
)
credits_js = (
    "/* Autorzy zdjęć przyrody. Pliki przeskalowano i zapisano jako WebP. */\n"
    "export const natureCredits = "
    + json.dumps(credit_rows, ensure_ascii=False, indent=2)
    + ";\n"
)
(ROOT / "js" / "data" / "nature.js").write_text(nature_js)
(ROOT / "js" / "data" / "nature-credits.js").write_text(credits_js)
credits_md = [
    "# Ilustracje kolekcji",
    "",
    "Naklejki w kolekcjach to oryginalne ilustracje tej gry.",
    "",
    "## Zdjęcia przyrody",
    "",
    "Zdjęcia w przedmiocie Przyroda pochodzą z Wikimedia Commons. Każdy plik został przeskalowany i zapisany jako WebP. Ta sama lista jest na ekranie **Autorzy zdjęć** w grze.",
    "",
]
for row in credit_rows:
    credits_md.append(
        f"- **{row['name']}** — {row['author']}, {row['license']}. [Źródło]({row['source']}). {row['change']}."
    )
(ROOT / "CREDITS.md").write_text("\n".join(credits_md) + "\n")
from collections import Counter
print(len(items), Counter(item["module"] for item in items))
print(Counter((item["module"], item["band"]) for item in items))
