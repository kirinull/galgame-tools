import json, os, urllib.request, time, re, uuid

# Load current JSON
P = r"C:\Users\29267\Desktop\galgamedata\tmp_export\data.galgames.json"
with open(P, "r", encoding="utf-8") as f:
    data = json.load(f)

proxy = os.environ.get("HTTP_PROXY", "http://127.0.0.1:7897")
urllib.request.install_opener(urllib.request.build_opener(
    urllib.request.ProxyHandler({"http": proxy, "https": proxy})))

VNDB = "https://api.vndb.org/kana/vn"
BGM = "https://api.bgm.tv"

def q_vndb(s):
    try:
        b = json.dumps({"filters":["search","=",s],"fields":"id,title,developers.name","results":1}).encode()
        r = urllib.request.Request(VNDB, data=b, headers={"Content-Type":"application/json","User-Agent":"FINALX/1"})
        with urllib.request.urlopen(r, timeout=10) as resp:
            d = json.loads(resp.read())
        rr = d.get("results", [])
        if rr:
            x = rr[0]
            devs = x.get("developers", [])
            dev = devs[0]["name"] if devs else None
            return ("v" + x["id"], x["title"], dev)
    except:
        pass
    return (None, None, None)

def q_bgm(s):
    encoded = urllib.request.quote(s.encode("utf-8"))
    url = f"{BGM}/search/subject/{encoded}?type=4&responseGroup=small&max_results=1"
    try:
        r = urllib.request.Request(url, headers={"User-Agent": "PVN/8"})
        with urllib.request.urlopen(r, timeout=10) as resp:
            d = json.loads(resp.read())
        rr = d.get("list", [])
        if rr:
            return str(rr[0]["id"])
    except:
        pass
    return None

# JP name lookup for games without VNDB
JP_LOOKUP = {
    "2白刃闪耀": "白刃きらめく恋いろは",
    "3与红叶同在": "紅葉とワンルーム",
    "想谈个恋爱FD1": "恋愛借りちゃいました FD1",
    "想谈个恋爱FD2": "恋愛借りちゃいました FD2",
    "想谈个恋爱本篇": "恋愛借りちゃいました",
    "恋狱月狂病": "カルタグラ",
    "幻圣剑姬": "幻聖剣姫セイクリッド",
    "KIMIKOIFLAG": "君と恋するフラグ",
    "丑小鸭": "みにくいアヒルの子",
    "公主与欲望": "姫欲望帝国",
    "若能与你相见": "できない私が",
    "住下体2": "抜きゲー 貧乳",
    "恋爱成双FD2": "フタマタ恋愛 結愛",
    "罪ノ光": "罪ノ光ランデヴー",
    "放课后的灰姑娘": "放課後のシンデレラ",
    "妹天堂2": "妹天堂2",
    "Memories Off 2th": "Memories Off After Rain",
    "Memories Off 3rd": "想い出にかわる君",
    "Memories Off 5th": "Memories Off とぎれた",
    "Memories Off 6th": "Memories Off 6",
    "Memories Off 7th": "Memories Off ゆびきり",
    "Memories Off 8th": "Memories Off Innocent Fille",
}

# Process existing games without VNDB
found_v = 0
found_b = 0
for g in data:
    name = g.get("Name", {}).get("Value", "")
    ids = g.get("Ids", [])
    while len(ids) < 3:
        ids.append(None)
    s = ids[2] if ids[2] and isinstance(ids[2], str) else ""
    
    has_v = "vndb:v" in s and "vndb:vv" not in s
    has_b = "bgm:" in s and "bgm:null" not in s
    
    if has_v and has_b:
        continue
    
    # Find JP name
    jp_name = None
    for key, val in JP_LOOKUP.items():
        if key in name:
            jp_name = val
            break
    
    if not has_v:
        search = jp_name or re.sub(r"^\[.*?\]\s*", "", name)
        search = re.sub(r"\s*(ai|GPT|gemini|Claude|汉化|官中|机翻).*", "", search, flags=re.IGNORECASE)
        vid, vt, dev = q_vndb(search)
        if vid:
            v_match = re.search(r"vndb:v(\d+)", s)
            b_match = re.search(r"bgm:(\d+)", s) if "bgm:" in s else None
            ym_match = re.search(r"ymgal:(\d+)", s) if "ymgal:" in s else None
            
            v_s = f"vndb:{vid}"
            b_s = f"bgm:{b_match.group(1)}" if b_match and b_match.group(1) != "null" else "bgm:null"
            ym_s = f"ymgal:{ym_match.group(1)}" if ym_match and ym_match.group(1) != "null" else "ymgal:null"
            ids[2] = f"{b_s},{v_s},{ym_s},steam:null"
            g["Ids"] = ids
            if dev and g.get("Developer", {}).get("Value", "") in ("——", ""):
                g["Developer"]["Value"] = dev
            found_v += 1
            print(f"VNDB {vid}: {name[:45]}")
    
    if not has_b:
        search = jp_name or re.sub(r"^\[.*?\]\s*", "", name)
        search = re.sub(r"\s*(ai|GPT|gemini|Claude|汉化|官中|机翻).*", "", search, flags=re.IGNORECASE)
        bid = q_bgm(search)
        if bid:
            ids[2] = re.sub(r"bgm:null", f"bgm:{bid}", ids[2] or "")
            if "bgm:" not in (ids[2] or ""):
                ids[2] = f"bgm:{bid},{ids[2] or 'vndb:null,ymgal:null,steam:null'}"
            g["Ids"] = ids
            found_b += 1
    
    time.sleep(0.2)
    
    if (found_v + found_b) % 15 == 0:
        with open(P, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
        print(f"  saved ({found_v} VNDB, {found_b} BGM)")

# Add missing games from disk
existing_names = {g.get("Name", {}).get("Value", "") for g in data}
root = r"E:\[Agalgame"
disk = [d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d)) and d != "suip" and d != "znewgalgame"]
missing = [d for d in disk if d not in existing_names]

print(f"\nAdding {len(missing)} missing games...")

for d in sorted(missing):
    cl = re.sub(r"^\[.*?\]\s*", "", d)
    
    jp = None
    for key, val in JP_LOOKUP.items():
        if key in cl:
            jp = val
            break
    
    vid, vt, dev = q_vndb(jp or cl)
    bid = q_bgm(jp or cl)
    
    entry = {
        "Uuid": str(uuid.uuid4()),
        "Name": {"Value": d, "IsLock": False},
        "Ids": [None, None, f"bgm:{bid or 'null'},vndb:{vid or 'null'},ymgal:null,steam:null", None, None, None, None, None],
        "Developer": {"Value": dev or "——", "IsLock": False},
        "Path": "",
        "ExePath": None,
        "ImagePath": {"Value": None, "IsLock": False},
        "HeaderImagePath": {"Value": None, "IsLock": False},
        "RssType": 2, "PvnUpdate": False, "PvnUploadProperties": 0,
        "AutoFetchStatus": {"HeaderImage": True, "Staff": False},
        "CnName": {}, "OriginalName": {}, "ChineseName": {},
        "Description": {"Value": "", "IsLock": False},
        "ReleaseDate": {"Value": "", "IsLock": False},
        "Rating": {}, "Tags": {"Value": [], "IsLock": False},
        "Characters": [], "PlayedTime": None, "TotalPlayTime": None,
        "Comment": {}, "MyRate": {},
    }
    data.append(entry)
    print(f"  + {d[:45]} VNDB:{vid or '-'} BGM:{bid or '-'}")
    time.sleep(0.25)

# Save final
with open(P, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False)

# Stats
has_v = sum(1 for g in data if "vndb:v" in str(g.get("Ids", [None]*3)[2] or "") and "vndb:vv" not in str(g.get("Ids", [None]*3)[2] or ""))
has_b = sum(1 for g in data if "bgm:" in str(g.get("Ids", [None]*3)[2] or "") and "bgm:null" not in str(g.get("Ids", [None]*3)[2] or ""))
has_d = sum(1 for g in data if g.get("Developer", {}).get("Value", "") not in ("——", ""))
print(f"\nFINAL: {len(data)} games | VNDB:{has_v} BGM:{has_b} Dev:{has_d}")
