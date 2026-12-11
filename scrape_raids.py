import json, re, sys, time, urllib.request
from bs4 import BeautifulSoup

URL = "https://leekduck.com/raid-bosses/"
TYPES = {"Normal","Fire","Water","Electric","Grass","Ice","Fighting","Poison","Ground","Flying",
         "Psychic","Bug","Rock","Ghost","Dragon","Dark","Steel","Fairy"}
RANGE = re.compile(r"^([\d,]+)\s*-\s*([\d,]+)$")

def num(s):
    return int(s.replace(",", ""))

def parse(lines):
    out = {k: [] for k in ["mega","lvl5","lvl3","lvl1","shadow_lvl5","shadow_lvl3","shadow_lvl1"]}
    shadow, tier, i, n = False, None, 0, len(lines)
    while i < n:
        t = lines[i]
        if t == "Shadow Raids":
            shadow, tier = True, None
        elif t == "Mega Raids":
            tier, shadow = "mega", False
        elif (m := re.match(r"^([135])-Star Raids$", t)):
            tier = ("shadow_lvl" if shadow else "lvl") + m.group(1)
        elif (tier and t == "CP" and i + 3 < n and lines[i+2] == "CP"
              and RANGE.match(lines[i+1]) and RANGE.match(lines[i+3])):
            j = i - 1
            while j >= 0 and lines[j] in TYPES:
                j -= 1
            a, b = RANGE.match(lines[i+1]), RANGE.match(lines[i+3])
            out[tier].append({
                "names": {"English": lines[j]},
                "cpRange": [num(a.group(1)), num(a.group(2))],
                "cpRangeBoost": [num(b.group(1)), num(b.group(2))],
            })
            i += 3
        i += 1
    return out

def main():
    req = urllib.request.Request(URL + "?nocache=" + str(int(time.time())),
        headers={
            "User-Agent": "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Mobile Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
            "Cache-Control": "no-cache",
            "Pragma": "no-cache",
        })
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8")
    print("HTML LENGTH:", len(html), "| HAS GENGAR:", "Gengar" in html, "| HAS SLOWBRO:", "Slowbro" in html)
    soup = BeautifulSoup(html, "html.parser")
    lines = [l.strip() for l in soup.get_text("\n").split("\n") if l.strip()]
    data = parse(lines)
    if not any(data.values()):
        print("TOTAL LINES:", len(lines))
        print("\n".join(lines[:120]))
        sys.exit("No raid data parsed - page layout may have changed")
    with open("raids.json", "w", encoding="utf-8") as f:
        json.dump({"currentList": data, "source": "leekduck.com"}, f, ensure_ascii=False, indent=1)
    print({k: [b["names"]["English"] for b in v] for k, v in data.items()})

if __name__ == "__main__":
    main()
