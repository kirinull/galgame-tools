"""VNDB suffix adder - with proxy support"""
import os, re, json, urllib.request, time

root = r"E:\[Agalgame"
VNDB = "https://api.vndb.org/kana/vn"

# Proxy from env
proxy = os.environ.get("HTTP_PROXY", "http://127.0.0.1:7897")
if proxy:
    opener = urllib.request.ProxyHandler({"http": proxy, "https": proxy})
    urllib.request.install_opener(urllib.request.build_opener(opener))
    print(f"Proxy: {proxy}")

def clean(name):
    n = re.sub(r"^\[.*?\]\s*", "", name)
    n = re.sub(r"\s*\{v\d+\}$", "", n)
    return n.strip()

def query(title):
    s = re.sub(r"\s*(v\d+[._]\d+|Ver[\d.]+).*", "", title)
    s = re.sub(r"[（(].*?[）)]", "", s)
    s = s.strip()[:50]
    if len(s) < 3:
        return None
    try:
        body = json.dumps({"filters":["search","=",s],"fields":"id,title","results":1}).encode()
        req = urllib.request.Request(VNDB, data=body,
            headers={"Content-Type":"application/json","User-Agent":"PX/2"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            d = json.loads(resp.read())
        results = d.get("results",[])
        if results:
            return (results[0]["id"], results[0]["title"])
    except Exception:
        pass
    return None

dirs = [d for d in os.listdir(root) if os.path.isdir(os.path.join(root,d)) and d not in ("suip","znewgalgame")]
todo = [(d, clean(d)) for d in dirs if not re.search(r"\{v\d+\}$", d)]
already = len(dirs) - len(todo)

print(f"Total: {len(dirs)}, already: {already}, need: {len(todo)}\n")

found = 0
failed = 0
for i, (folder, cl) in enumerate(todo):
    result = query(cl)
    if result:
        vid, title = result
        new_name = re.sub(r"\s*\{v\d+\}$", "", folder) + " {" + vid + "}"
        try:
            os.rename(os.path.join(root, folder), os.path.join(root, new_name))
            found += 1
            print(f"OK {vid}: {cl[:30]:30s} {title[:40]}")
        except Exception as e:
            failed += 1
            print(f"ERR: {cl[:30]} {e}")
    else:
        failed += 1
        if failed <= 25:
            print(f"FAIL: {cl[:50]}")

    if (i + 1) % 50 == 0:
        print(f"  [{i+1}/{len(todo)} done, {found} found]")
    
    time.sleep(0.15)

final = sum(1 for d in os.listdir(root) if os.path.isdir(os.path.join(root,d)) and d not in ("suip","znewgalgame") and re.search(r"\{v\d+\}$", d))
print(f"\nDone: {final}/{len(dirs)} with suffix ({found} new)")
