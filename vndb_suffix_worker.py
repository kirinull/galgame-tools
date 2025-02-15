import os, re, json, urllib.request, time, sys

root = r"E:\[Agalgame"
VNDB = "https://api.vndb.org/kana/vn"
logfile = r"F:\openhanako\galgame_tools\vndb_suffix_log.txt"

def log(msg):
    print(msg)
    with open(logfile, "a", encoding="utf-8") as f:
        f.write(msg + "\n")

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
            headers={"Content-Type":"application/json","User-Agent":"VNDBSuffix/2"})
        with urllib.request.urlopen(req, timeout=12) as resp:
            d = json.loads(resp.read())
        results = d.get("results",[])
        if results:
            return (results[0]["id"], results[0]["title"])
    except:
        pass
    return None

dirs = [d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d)) and d not in ("suip", "znewgalgame")]
todo = [(d, clean(d)) for d in dirs if not re.search(r"\{v\d+\}$", d)]

with open(logfile, "w", encoding="utf-8") as f:
    f.write(f"Starting: {len(todo)} to process, {len(dirs)} total\n")

found = 0
failed_list = []

for i, (folder, cl) in enumerate(todo):
    result = query(cl)
    if result:
        vid, vtitle = result
        src = os.path.join(root, folder)
        new_name = re.sub(r"\s*\{v\d+\}$", "", folder) + " {" + vid + "}"
        try:
            os.rename(src, os.path.join(root, new_name))
            found += 1
        except Exception as e:
            log(f"  RENAME ERR: {folder[:50]} {e}")
    else:
        failed_list.append(folder)

    if (i + 1) % 50 == 0:
        log(f"Progress: {i+1}/{len(todo)}, found {found}")

    time.sleep(0.3)

final = sum(1 for d in os.listdir(root) if os.path.isdir(os.path.join(root,d)) and d not in ("suip","znewgalgame") and re.search(r"\{v\d+\}$", d))
log(f"\nDONE: {final}/{len(dirs)} with suffix ({found} new)")
if failed_list:
    log(f"\nFailed ({len(failed_list)}):")
    for f in failed_list[:20]:
        log(f"  {f}")
