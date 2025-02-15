import json, urllib.request, time, re, os

VNDB = "https://api.vndb.org/kana/vn"
P = r"C:\Users\29267\Desktop\galgamedata\PotatoVN_26-05-29.pvexport\data.galgames.json"

def query(title):
    for _ in range(2):
        try:
            body = json.dumps({"filters": ["search", "=", title], "fields": "id,title,developers.name", "results": 2})
            req = urllib.request.Request(VNDB, data=body.encode(), headers={"Content-Type": "application/json", "User-Agent": "Final2/1"})
            with urllib.request.urlopen(req, timeout=15) as resp:
                d = json.loads(resp.read())
            rr = d.get("results", [])
            if rr:
                return rr[0]
        except:
            time.sleep(1)
    return None

# Round 3: aggressive searches for remaining titles
EXTRA = {
    "YARISUTEMESUBUTA v4.00": "yarisute mesubuta",
    "見習いモビィと風待ちの島": "minarai moby to kazamachi",
    "かけはな 刹那にかける恋はなびSS 小鞠とワンルーム": "setsuna kakeru koi hanabi",
    "かけはな 刹那にかける恋はなびSS 撫子とワンルーム": "setsuna nadeshiko",
    "次元错位恋人!!_ai": "jigen zure koibito",
    "眼眸之城与梦境少女": "hitomi no shiro yume no shoujo",
    "恥辱連鎖": "chijoku rensa",
    "爱莉娅嘉年华FD": "aria carnival fuga",
    "苍蓝彼端": "aokana four rhythm perfect edition",
    "KissMeEverydaylolita": "mainichi kiss shite lolita",
    "异次元屋敷怪异录": "ijigen yashiki kaiiroku",
    "青少年药物": "yakubutsu mousou satsujin",
    "五分钟的邂逅": "go funkan no deai",
    "这份恋情": "sono koi horyuu ni tsuki",
    "若能与你再次相见": "dekinakatta watashi",
}

# Partial name matching
def clean_name(name):
    n = re.sub(r"^\[.*?\]\s*", "", name)
    n = re.sub(r"\s*\{v\d+\}$", "", n).strip()
    return n

with open(P, "r", encoding="utf-8") as f:
    data = json.load(f)

found2 = 0
for g in data:
    name_val = g.get("Name", {}).get("Value", "")
    cl = clean_name(name_val)
    
    ids = g.get("Ids", [])
    while len(ids) < 3:
        ids.append(None)
    if "vndb:v" in str(ids[2] or ""):
        continue
    
    # Check extra map by partial match
    search_term = None
    for key, val in EXTRA.items():
        if key in cl:
            search_term = val
            break
    
    if not search_term:
        search_term = re.sub(r"\s*(ai|AI|GPT|gemini|Claude|汉化|官中|机翻).*", "", cl)[:40]
    
    result = query(search_term)
    if result:
        vid = result["id"]
        devs = result.get("developers", [])
        dev = devs[0]["name"] if devs else None
        id_str = ids[2] if ids[2] and isinstance(ids[2], str) else ""
        if "vndb:null" in id_str:
            ids[2] = id_str.replace("vndb:null", "vndb:" + vid)
        else:
            ids[2] = "bgm:null,vndb:" + vid + ",ymgal:null,steam:null"
        g["Ids"] = ids
        if dev and g.get("Developer", {}).get("Value", "") in ("——", "", None):
            g["Developer"]["Value"] = dev
        found2 += 1
        print("OK: " + cl[:40] + " -> " + vid + " [" + str(dev or "?") + "]")
    else:
        print("FAIL: " + cl[:50])
    
    time.sleep(0.3)

with open(P, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False)

has = sum(1 for g in data if "vndb:v" in str(g.get("Ids", [None]*3)[2] or ""))
print("\nTotal: " + str(has) + "/" + str(len(data)) + " VNDB IDs")
print("New found: " + str(found2))
