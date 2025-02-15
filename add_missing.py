"""Add missing 47 games to JSON with VNDB+BGM"""
import json, re, os, urllib.request, time, uuid

P = r"C:\Users\29267\Desktop\galgamedata\tmp_export\data.galgames.json"

proxy = os.environ.get("HTTP_PROXY", "http://127.0.0.1:7897")
urllib.request.install_opener(urllib.request.build_opener(
    urllib.request.ProxyHandler({"http": proxy, "https": proxy})))

VNDB = "https://api.vndb.org/kana/vn"
BGM = "https://api.bgm.tv"

with open(P, "r", encoding="utf-8") as f:
    data = json.load(f)

existing_names = {g.get("Name", {}).get("Value", "") for g in data}

root = r"E:\[Agalgame"
all_disk = [d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d)) and d != "suip"]
missing = [d for d in all_disk if d not in existing_names and d != "znewgalgame"]

def clean_name(name):
    return re.sub(r"^\[.*?\]\s*", "", name)

def query_vndb(title):
    s = re.sub(r"\s*(v\d+[._]\d+|Ver[\d.]+).*", "", title)
    s = re.sub(r"[（(].*?[）)]", "", s)
    s = re.sub(r"\s+(ai|GPT|gemini|Claude|汉化|官中|机翻|无修正|HD|4K|FHD).*", "", s, flags=re.IGNORECASE)
    s = s.strip()[:50]
    if len(s) < 3:
        return None
    try:
        b = json.dumps({"filters":["search","=",s],"fields":"id,title,developers.name","results":1}).encode()
        r = urllib.request.Request(VNDB, data=b, headers={"Content-Type":"application/json","User-Agent":"ADD/1"})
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
    return None

def query_bgm(name):
    cl = re.sub(r"\s*(ai|GPT|gemini|Claude|汉化|官中|机翻|无修正|部分无修正|HD|4K|FHD|STEAM)\S*", "", name, flags=re.IGNORECASE)
    cl = cl.strip()[:40]
    if len(cl) < 2:
        return None
    url = f"{BGM}/search/subject/{urllib.request.quote(cl)}?type=4&responseGroup=small&max_results=1"
    try:
        r = urllib.request.Request(url, headers={"User-Agent": "PVN/4"})
        with urllib.request.urlopen(r, timeout=10) as resp:
            d = json.loads(resp.read())
        rr = d.get("list", [])
        if rr:
            return str(rr[0]["id"])
    except:
        pass
    return None

print(f"Adding {len(missing)} games to JSON\n")

added = 0
for d in sorted(missing):
    cl = clean_name(d)
    
    # Query VNDB
    vndb_result = query_vndb(cl)
    vndb_id = vndb_result[0] if vndb_result else None
    vndb_title = vndb_result[1] if vndb_result else None
    dev = vndb_result[2] if vndb_result else None
    
    # Query BGM
    bgm_id = query_bgm(cl)
    
    if vndb_id or bgm_id:
        # Create entry
        entry = {
            "Uuid": str(uuid.uuid4()),
            "Name": {"Value": d, "IsLock": False},
            "Ids": [
                None, None,
                f"bgm:{bgm_id or 'null'},vndb:{vndb_id or 'null'},ymgal:null,steam:null",
                None, None, None, None, None
            ],
            "Developer": {"Value": dev or "——", "IsLock": False},
            "Path": "",
            "ExePath": None,
            "ImagePath": {"Value": None, "IsLock": False},
            "HeaderImagePath": {"Value": None, "IsLock": False},
            "RssType": 2,
            "PvnUpdate": False,
            "PvnUploadProperties": 0,
            "AutoFetchStatus": {"HeaderImage": True, "Staff": False},
            "CnName": {},
            "OriginalName": {},
            "ChineseName": {},
            "Description": {"Value": "", "IsLock": False},
            "ReleaseDate": {"Value": "", "IsLock": False},
            "Rating": {},
            "Tags": {"Value": [], "IsLock": False},
            "Characters": [],
            "PlayedTime": None,
            "TotalPlayTime": None,
            "Comment": {},
            "MyRate": {},
        }
        data.append(entry)
        added += 1
        print(f"  + {cl[:40]:40s} VNDB:{vndb_id or '-'} BGM:{bgm_id or '-'}")
    else:
        print(f"  SKIP {cl[:50]}")
    
    # Save every 15
    if added % 15 == 0:
        with open(P, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
        print(f"  saved ({added} added)")
    
    time.sleep(0.3)

with open(P, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False)

print(f"\nTotal: {len(data)} games ({added} new)")
