import os, re, shutil, json, urllib.request

PATH = r"E:\[Agalgame"

# 1. VNDB for doinaka_brother
VNDB = "https://api.vndb.org/kana/vn"
p = json.dumps({"filters":["search","=","doinaka"],"fields":"title,developers.name","results":3}).encode()
r = urllib.request.Request(VNDB, data=p, headers={"Content-Type":"application/json","User-Agent":"F/1"})
with urllib.request.urlopen(r, timeout=10) as resp:
    d = json.loads(resp.read())
for x in d.get("results",[]):
    dev = x.get("developers",[])
    dev_name = dev[0]["name"] if dev else "?"
    print("doinaka -> " + x.get("title","?") + " [" + dev_name + "]")

# 2. Create suip dir
suip = os.path.join(PATH, "suip")
os.makedirs(suip, exist_ok=True)

# 3. Find and move fragments
frag_keywords = [
    "_data", "_burstdebug", "_backupthisfolder_butdontshipitwithyourgame",
    ".potatovn", "steam_settings", "tg频道", "lsplistgame", "资源来自",
    "补丁备份", "汉化补丁备份", "r18完整", "免dvd", "免cd", "nodvd",
    "字体备份", "wallpaper", "iconset", ".app$", "wmp10",
    "デジタル設定資料集", "sound collection", "ドラマ",
]

def is_fragment(name):
    low = name.lower()
    for kw in frag_keywords:
        if kw in low:
            return True
    # Endswith patterns
    if low.endswith("_data") or low.endswith("_burstdebuginformation_donotship"):
        return True
    if low.endswith("_backupthisfolder_butdontshipitwithyourgame"):
        return True
    # Empty or near-empty
    full = os.path.join(PATH, name)
    if os.path.isdir(full):
        try:
            subs = os.listdir(full)
            if not subs or all(s.startswith('.') for s in subs):
                return True
        except:
            pass
    return False

moved = 0
for f in sorted(os.listdir(PATH)):
    full = os.path.join(PATH, f)
    if not os.path.isdir(full): continue
    if f == "suip": continue
    
    if is_fragment(f):
        # Strip [Company] prefix for cleaner name in suip
        dst = os.path.join(suip, f)
        try:
            if not os.path.exists(dst):
                shutil.move(full, dst)
                moved += 1
        except Exception as e:
            pass

print("\nMoved to suip: " + str(moved))

# 4. Count remaining
remaining = [f for f in os.listdir(PATH) if os.path.isdir(os.path.join(PATH, f))]
print("Remaining folders: " + str(len(remaining)))
