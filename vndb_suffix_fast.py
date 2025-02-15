"""Fast VNDB suffix - single attempt, covering all 440 folders."""
import os, re, json, urllib.request, time

root = r"E:\[Agalgame"
VNDB = "https://api.vndb.org/kana/vn"

def clean_name(name):
    n = re.sub(r"^\[.*?\]\s*", "", name)
    n = re.sub(r"\s*\{v\d+\}$", "", n)
    return n.strip()

def query(title):
    s = re.sub(r"\s*(v\d+[._]\d+|Ver[\d.]+).*", "", title)
    s = re.sub(r"（.*?）", "", s)
    s = s.strip()[:50]
    if len(s) < 3:
        return None
    try:
        body = json.dumps({"filters":["search","=",s],"fields":"id,title","results":1}).encode()
        req = urllib.request.Request(VNDB, data=body,
            headers={"Content-Type":"application/json","User-Agent":"FastV/1"})
        with urllib.request.urlopen(req, timeout=8) as resp:
            d = json.loads(resp.read())
        r = d.get("results",[])
        if r:
            return ("v"+r[0]["id"], r[0]["title"])
    except:
        pass
    return None

dirs = [d for d in os.listdir(root) if os.path.isdir(os.path.join(root,d)) and d not in ("suip","znewgalgame")]
old = sum(1 for d in dirs if re.search(r"\{v\d+\}$", d))
clean_map = {clean_name(d): d for d in dirs}

print(f"Total: {len(dirs)}, already: {old}, to query: {len(dirs)-old}")
todo = {c:d for c,d in clean_map.items() if not re.search(r"\{v\d+\}$", d)}

found = 0
failed = 0
for clean, folder in sorted(todo.items(), key=lambda x: x[0]):
    result = query(clean)
    if result:
        vid, vtitle = result
        src = os.path.join(root, folder)
        base = re.sub(r"\s*\{v\d+\}$", "", folder)
        new_name = base + " {" + vid + "}"
        if folder != new_name:
            try:
                os.rename(src, os.path.join(root, new_name))
            except:
                pass
        found += 1
    else:
        failed += 1
        if failed <= 10:
            print(f"  FAIL: {clean[:40]}")
    time.sleep(0.15)

final = sum(1 for d in os.listdir(root) if os.path.isdir(os.path.join(root,d)) and d not in ("suip","znewgalgame") and re.search(r"\{v\d+\}$", d))
print(f"\nFinal: {final}/{len(dirs)}")
