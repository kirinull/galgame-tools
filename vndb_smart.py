import os, re, json, urllib.request, time

root = r"E:\[Agalgame"
VNDB = "https://api.vndb.org/kana/vn"
proxy = os.environ.get("HTTP_PROXY", "http://127.0.0.1:7897")
urllib.request.install_opener(urllib.request.build_opener(
    urllib.request.ProxyHandler({"http": proxy, "https": proxy})))

SMART = {
    "思影": "omokage",
    "恋爱成双FD1": "futamata renai seikou fd",
    "恋爱成双FD2": "futamata renai seikou fd2",
    "amakano2plus": "amakano 2",
    "次元错位": "jigenzure koibito",
    "废村少女-番外": "haison shoujo bangai",
    "七之不思议": "nanatsu no fushigi",
    "天结": "amayui castle meister",
    "AST_FHD_chs": "irotoridori hikari",
    "AST_FHD_FINALE": "irotoridori sekai",
    "G线上的魔王": "g-senjou no maou",
    "1灰色的果实": "grisaia no kajitsu",
    "Nagarubosh": "nagaruboshi",
    "Rorolog": "rorolog",
    "想谈个恋爱": "koikake",
    "放课后的灰姑娘": "houkago cinderella",
    "因为妹妹": "imouto ga motechau",
    "放学后的灰姑娘": "houkago cinderella",
    "五分钟的邂逅": "5 funkan deai",
    "我的一人战争": "boku no hitori sensou",
    "Memories Off 1st sequel": "memories off after rain",
    "Memories Off 3rd Omoide": "omoide ni kawaru",
    "Memories Off 4th Sorekara": "memories off sorekara",
    "Memories Off 4th sequel": "memories off sorekara again",
    "Memories Off 5th Togireta": "memories off togireta film",
    "Memories Off 5th sequel": "memories off encore",
    "Memories Off 6th T-wave": "memories off 6",
    "Memories Off 7th Yubikiri": "memories off 7",
    "Memories Off 8th fd": "memories off innocent fille dearest",
    "Memories Off 8th -Innocent": "memories off innocent fille",
    "Memories Off Duet": "memories off duet",
    "向阳之处": "hinata no tsuki",
    "戦国の黒百合": "sengoku no kuroyuri",
    "白色相簿2 Special": "white album 2 special",
    "見習いモビィ": "minarai moby",
    "Arcana Alchemia": "arcana alchemia",
    "与你相连的恋爱flag": "kimi to tsunagaru",
    "雨恋": "ame koi",
    "异世界病娇": "yandere na majo san shimai",
    "青少年药物": "seishounen yakubutsu",
    "Boku ga Tenshi": "boku ga tenshi ni natta wake",
    "アマツツミ": "amatsutsumi",
    "七色的轮回转生": "nanairo reincarnation",
    "这份恋情": "sono koi horyuu",
    "异次元屋敷": "ijigen yashiki",
    "苍蓝彼端的四重奏": "aokana perfect",
    "苍蓝彼端 EXTRA2": "aokana extra 2",
    "苍蓝彼端 Extra1": "aokana extra 1",
    "The Expression Amrilato": "expression amrilato",
    "眼眸之城": "hitomi no shiro",
    "古色迷宮": "furuiro meikyuu",
    "Kagura Genesis": "kagura genesis",
    "YARISUTE": "yarisute mesubuta",
    "Hayasaki": "hayasaki no kuroyuri",
    "Kimi_no_Hitomi": "kimi no hitomi ni hit me",
    "樱之诗": "sakura no uta",
}

def clean(n):
    n = re.sub(r"^\[.*?\]\s*", "", n)
    n = re.sub(r"\s*\{v\d+\}$", "", n).strip()
    return n

def query(title):
    s = title.strip()[:50]
    if len(s) < 3:
        return None
    try:
        b = json.dumps({"filters":["search","=",s],"fields":"id,title","results":1}).encode()
        r = urllib.request.Request(VNDB, data=b,
            headers={"Content-Type":"application/json","User-Agent":"SM2/1"})
        with urllib.request.urlopen(r, timeout=8) as resp:
            d = json.loads(resp.read())
        rr = d.get("results", [])
        if rr:
            return (rr[0]["id"], rr[0]["title"])
    except:
        pass
    return None

dirs = [d for d in os.listdir(root) if os.path.isdir(os.path.join(root,d)) and d not in ("suip","znewgalgame")]
todo = [(d, clean(d)) for d in dirs if not re.search(r"\{v\d+\}$", d)]

print(f"Remaining: {len(todo)}\n")

found = 0
for folder, cl in todo:
    if cl == "Making2":
        continue

    search = cl
    for key, val in SMART.items():
        if key in cl:
            search = val
            break

    r = query(search)
    if r:
        vid, title = r
        new = re.sub(r"\s*\{v\d+\}$", "", folder) + " {" + vid + "}"
        os.rename(os.path.join(root, folder), os.path.join(root, new))
        found += 1
        print(f"OK {vid}: {cl[:35]:35s} {title[:40]}")
    else:
        print(f"FAIL: {cl[:55]}")
    time.sleep(0.15)

final = sum(1 for d in os.listdir(root) if os.path.isdir(os.path.join(root,d)) and d not in ("suip","znewgalgame") and re.search(r"\{v\d+\}$", d))
print(f"\nFinal: {final}/{len(dirs)} ({found} new)")
