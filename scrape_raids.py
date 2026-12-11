import json, re, sys, urllib.request
from bs4 import BeautifulSoup

URL = "https://leekduck.com/raid-bosses/"
TYPES = {"Normal","Fire","Water","Electric","Grass","Ice","Fighting","Poison","Ground","Flying",
         "Psychic","Bug","Rock","Ghost","Dragon","Dark","Steel","Fairy"}
CP = re.compile(r"^CP\s*([\d,]+)\s*-\s*([\d,]+)$")

def num(s):
    return int(s.replace(",", ""))

def parse(lines):
    out = {k: [] for k in ["mega","lvl5","lvl3","lvl1","shadow_lvl5","shadow_lvl3","shadow_lvl1"]}
    shadow, tier, i = False, None, 0
    while i < len(lines):
        t = lines[i]
        if re.match(r"^Shadow Raids$", t):
            shadow, tier = True, None
        elif re.match(r"^Mega Raids$", t):
            tier, shadow = "mega", False
        elif (m := re.match(r"^([135])-Star Raids$", t)):
            tier = ("shadow_lvl" if shadow else "lvl") + m.group(1)
        elif tier and CP.match(t) and i + 1 < len(lines) and CP.match(lines[i + 1]):
            j = i - 1
            while j >= 0 and lines[j] in TYPES:
                j -= 1
            name = lines[j]
            a, b = CP.match(t), CP.match(lines[i + 1])
            out[tier].append({
                "names": {"English": name},
                "cpRange": [num(a.group(1)), num(a.group(2))],
                "cpRangeBoost": [num(b.group(1)), num(b.group(2))],
            })
            i += 1
        i += 1
    return out

def main():
    req = urllib.request.Request(URL, headers={"User-Agent": "raid-widget-personal/1.0"})
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8")
    soup = BeautifulSoup(html, "html.parser")
    lines = [l.strip() for l in soup.get_text("\n").split("\n") if l.strip()]
    data = parse(lines)
    if not any(data.values()):
        print("TOTAL LINES:", len(lines))
        print("\n".join(lines[:120]))
        sys.exit("No raid data parsed - page layout may have changed")
    with open("raids.json", "w", encoding="utf-8") as f:
        json.dump({"currentList": data, "source": "leekduck.com"}, f, ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main()
