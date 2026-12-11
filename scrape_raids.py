import json, re, sys, urllib.request
from bs4 import BeautifulSoup

URL = "https://gonewsadvanced.com/raids/"
HEAD = re.compile(r"(Shadow raids)|Mega\s*\d+\s*bosse?s?|([135])\s*★\s*\d+\s*bosse?s?")
BOSS = re.compile(r"^\s*(.+?)\s*100%\s*CP\s*\**\s*([\d,]+)\s*\**\s*weather boosted\s*\**\s*([\d,]+)", re.S)

def parse(text):
    out = {k: [] for k in ["mega","lvl5","lvl3","lvl1","shadow_lvl5","shadow_lvl3","shadow_lvl1"]}
    text = text[text.find("Raid bosses"):]
    shadow, tier = False, None
    for piece in re.split(r"can be\s*shiny", text):
        m = BOSS.match(piece)
        if m:
            name = m.group(1).strip()
            if tier:
                a, b = int(m.group(2).replace(",", "")), int(m.group(3).replace(",", ""))
                out[tier].append({"names": {"English": ("Shadow " + name) if shadow else name},
                                  "cpRange": [a, a], "cpRangeBoost": [b, b]})
        for h in HEAD.finditer(piece):
            if h.group(1):
                shadow, tier = True, None
            elif h.group(2):
                tier = ("shadow_lvl" if shadow else "lvl") + h.group(2)
            else:
                tier, shadow = "mega", False
    return out

def main():
    req = urllib.request.Request(URL, headers={
        "User-Agent": "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Mobile Safari/537.36"})
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8")
    text = BeautifulSoup(html, "html.parser").get_text(" ")
    data = parse(text)
    if not any(data.values()):
        print(text[:1500])
        sys.exit("No raid data parsed - page layout may have changed")
    with open("raids.json", "w", encoding="utf-8") as f:
        json.dump({"currentList": data, "source": "gonewsadvanced.com"}, f, ensure_ascii=False, indent=1)
    print({k: [b["names"]["English"] for b in v] for k, v in data.items()})

if __name__ == "__main__":
    main()
