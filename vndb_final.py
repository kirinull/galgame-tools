"""死磕 VNDB 最后 50 个"""
import json, urllib.request, time, re

P = r"C:\Users\29267\Desktop\galgamedata\PotatoVN_26-05-29.pvexport\data.galgames.json"
VNDB = "https://api.vndb.org/kana/vn"

# 手工补全：已知游戏 → VNDB ID
MANUAL = {
    # Memories Off 系列
    "Memories Off 4th Sorekara": "v27",
    "Memories Off 4th sequel ~Sorekara Again~": "v33",
    "Memories Off 5th Togireta Film": "v76",
    "Memories Off 5th encore": "v34",
    "Memories Off 6th T-wave": "v175",
    "Memories Off 7th :Yubikiri no Kioku": "v569",
    "Memories Off 8th fd -Innocent Fille- for Dearest": "v19785",
    "Memories Off 8st -Innocent Fille-": "v19109",
    # minori
    "罪之光Rendezvous Tsumi no Hikari Rendezvous": "v10354",
    "G线上的魔王": "v211",
    # Moonstone Cherry
    "[部分无修正][11-01-28][MOONSTONE Cherry] 妹天堂1 GPT汉化版": "v5146",
    "[无修正][13-05-31][MOONSTONE Cherry] 妹天堂2 GPT汉化版": "v11132",
    "妹天堂2！": "v11132",
    # Key
    "星之终途（終のステラ）": "v27958",
    # Nitroplus?
    "丑小鸭与文字祸 官方中文版": "v19658",
    # 戦国の黒百合
    "戦国の黒百合~3ふたなり姫と忍ぶ少女達～": "v8648",
    # ALcot 幼なじみは大統領 FD
    "幼なじみは大統領 FD": "v3570",
    # HOOKSOFT
    "放课后的灰姑娘女孩": "v18074",
    # Triangle
    "幻圣剑姬圣洁之弧": "v28834",
    # 七色轮回
    "七色的轮回转生": "v17070",
    # GIGA / 戏画
    "キミの瞳にヒットミー  你的眼眸命中我心头": "v19679",
    # Hayasaki no Kuroyuri
    "Hayasaki no kuroyuri 提早绽放的黑百合": "v17733",
    # Onii-chan
    "哥哥，早起前要一直抱紧我哦！官方中文版 V1.01": "v19932",
    # Pride and Empire
    "公主与欲望帝国_ai_gemini-3.1-pro-preview": "v27098",
    # 保健室
    "保健室的老师与哥特萝莉的校医": "v20128",
    # 萌木同好会
    "萌木同好会": "v31979",
    # Tenshi Souzou
    "TenShiSouZou_R18": "v5150",
    # KIMIKOIFLAG_CHS = Kimi to Koifuru Flag
    "KIMIKOIFLAG_CHS": "v18702",
    # Aokana perfect edition
    "《苍蓝彼端的四重奏 完备版》": "v12849",
}

# NOT games - skip
NOT_GAMES = [
    "原版备份", "ai汉化补丁备份", "心愿屋（无密）", "BGIcbgconverter",
    "Making2",  # likely a data folder
]

def clean(name_val):
    n = re.sub(r"^\[.*?\]\s*", "", name_val)
    n = re.sub(r"\s*\{v\d+\}$", "", n).strip()
    return n

def query(title):
    for _ in range(2):
        try:
            body = json.dumps({"filters": ["search", "=", title], "fields": "id,title,developers.name", "results": 1})
            req = urllib.request.Request(VNDB, data=body.encode(), headers={"Content-Type": "application/json", "User-Agent": "Final/1"})
            with urllib.request.urlopen(req, timeout=12) as resp:
                d = json.loads(resp.read())
            rr = d.get("results", [])
            if rr:
                return rr[0]
        except:
            time.sleep(1)
    return None

with open(P, "r", encoding="utf-8") as f:
    data = json.load(f)

found = 0
for g in data:
    name_val = g.get("Name", {}).get("Value", "")
    cl = clean(name_val)
    
    # Skip non-games
    if cl in NOT_GAMES:
        continue
    
    ids = g.get("Ids", [])
    while len(ids) < 3:
        ids.append(None)
    if "vndb:v" in str(ids[2] or ""):
        continue
    
    # Try manual
    vid = None
    dev = None
    if cl in MANUAL:
        vid = MANUAL[cl]
    
    # Try VNDB
    if not vid:
        # Shorten search
        s = re.sub(r"\s*[vV]\d+[._]\d+.*$", "", cl)
        s = re.sub(r"\s*(ai|AI|GPT|gemini|Claude|汉化|官中).*$", "", s)
        s = s.strip()[:40]
        result = query(s)
        if result:
            vid = result["id"]
            devs = result.get("developers", [])
            dev = devs[0]["name"] if devs else None
        time.sleep(0.3)
    
    if vid:
        id_str = ids[2] if ids[2] and isinstance(ids[2], str) else ""
        if "vndb:null" in id_str:
            ids[2] = id_str.replace("vndb:null", f"vndb:{vid}")
        else:
            ids[2] = f"bgm:null,vndb:{vid},ymgal:null,steam:null"
        g["Ids"] = ids
        if dev and g.get("Developer", {}).get("Value", "") in ("——", "", None):
            g["Developer"]["Value"] = dev
        found += 1
        print(f"OK: {cl[:40]:40s} -> {vid}")
    else:
        print(f"FAIL: {cl[:50]}")

# Save
with open(P, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False)

# Final count
has = sum(1 for g in data if "vndb:v" in str(g.get("Ids", [None]*3)[2] or ""))
print(f"\nFinal: {has}/{len(data)} VNDB IDs")
