import os, re, json, urllib.request, time

root = r"E:\[Agalgame"
VNDB = "https://api.vndb.org/kana/vn"

def query(title):
    s = re.sub(r"\s*(v\d+[._]\d+|Ver[\d.]+).*", "", title)
    s = re.sub(r"[（(].*?[）)]", "", s)
    s = s.strip()[:50]
    if len(s) < 3:
        return None
    try:
        body = json.dumps({"filters":["search","=",s],"fields":"id,title","results":1}).encode()
        req = urllib.request.Request(VNDB, data=body,
            headers={"Content-Type":"application/json","User-Agent":"B/1"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            d = json.loads(resp.read())
        results = d.get("results",[])
        if results:
            return ("v"+results[0]["id"], results[0]["title"])
    except Exception as e:
        pass
    return None

dirs = [d for d in os.listdir(root) if os.path.isdir(os.path.join(root,d)) and d not in ("suip","znewgalgame")]

def clean_name(name):
    n = re.sub(r"^\[.*?\]\s*", "", name)
    n = re.sub(r"\s*\{v\d+\}$", "", n)
    return n.strip()

todo = [(d, clean_name(d)) for d in dirs]
# Only process ones without suffix
todo = [(d,c) for d,c in todo if not re.search(r"\{v\d+\}$", d)]
print(f"To process: {len(todo)}")

found = 0
for folder, clean in todo:
    result = query(clean)
    if result:
        vid, vtitle = result
        src = os.path.join(root, folder)
        new_name = re.sub(r"\s*\{v\d+\}$", "", folder) + " {" + vid + "}"
        try:
            os.rename(src, os.path.join(root, new_name))
        except:
            pass
        found += 1
        print(f"  {vid} {clean[:30]:30s} -> {vtitle[:40]}")
    else:
        print(f"  FAIL {clean[:50]}")
    time.sleep(0.3)

final = sum(1 for d in os.listdir(root) if os.path.isdir(os.path.join(root,d)) and d not in ("suip","znewgalgame") and re.search(r"\{v\d+\}$", d))
print(f"\n{final}/{len(dirs)} done, {found} new")
