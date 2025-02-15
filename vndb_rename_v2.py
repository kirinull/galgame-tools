import os, re, json, urllib.request, time

PATH = r"E:\[Agalgame"
VNDB = "https://api.vndb.org/kana/vn"

def clean_name(name):
    n = name.strip()
    n = re.sub(r'^\[.*?\]\s*', '', n)
    n = re.sub(r'【[^】]*】\s*', '', n)
    n = re.sub(r'\.[7zr]+$', '', n, flags=re.I)
    n = re.sub(r'\s*[vV]\d+[._]\d+.*$', '', n)
    n = re.sub(r'[～~―].*$', '', n)
    n = re.sub(r'\s*(GPT|Claude|gemini|qwen|grok|AI|汉化|官中|无码|步兵|机翻|翻译).*$', '', n, flags=re.I)
    n = re.sub(r'\s*(_Data|_BurstDebugInformation.*|_BackUpThisFolder.*)$', '', n)
    n = re.sub(r'[\s！!。、・　（）()／/]+$', '', n)
    n = re.sub(r'\s+', ' ', n)
    return n.strip()[:60]

def safe_company(name):
    n = name.strip()
    n = re.sub(r'[<>:\"/\\|?*]', '', n)
    return n

def query_vndb(title):
    for attempt in range(3):
        try:
            p = json.dumps({"filters":["search","=",title],"fields":"title,developers.name","results":2}).encode()
            r = urllib.request.Request(VNDB, data=p, headers={"Content-Type":"application/json","User-Agent":"Fix/3"})
            with urllib.request.urlopen(r, timeout=15) as resp:
                d = json.loads(resp.read())
            rr = d.get("results",[])
            if rr and rr[0].get("developers"):
                dev = rr[0]["developers"][0]["name"]
                en_title = rr[0].get("title", "")
                return dev, en_title
            return None, None
        except Exception as e:
            if attempt < 2:
                time.sleep(1)
            else:
                return None, None
    return None, None

folders = sorted([f for f in os.listdir(PATH) if os.path.isdir(os.path.join(PATH, f))])
print(f"Found {len(folders)} folders")

ok = 0
skip = 0
noesis_fixed = 0

with open("F:/openhanako/vndb_rename_v2.txt", "w", encoding="utf-8") as log:
    log.write("VNDB verification results\n\n")
    
    for i, folder in enumerate(folders):
        cn = clean_name(folder)
        if len(cn) < 3:
            skip += 1; continue
        
        # Extract current tag
        cur_tag = ""
        m = re.match(r'^\[(.+?)\]', folder)
        if m: cur_tag = m.group(1)
        
        dev, en_title = query_vndb(cn)
        time.sleep(0.25)
        
        if not dev:
            skip += 1
            if i < 30 or skip <= 40:
                log.write(f"FAIL: {folder}\n")
            continue
        
        company = safe_company(dev)
        new_name = f"[{company}]{cn}"
        
        if new_name == folder:
            ok += 1
        else:
            old_path = os.path.join(PATH, folder)
            new_path = os.path.join(PATH, new_name)
            if not os.path.exists(new_path):
                try:
                    os.rename(old_path, new_path)
                    ok += 1
                    if cur_tag == "Noesis":
                        noesis_fixed += 1
                    log.write(f"RENAME: {folder}\n      -> {new_name}\n")
                except Exception as e:
                    skip += 1
                    log.write(f"ERR: {folder} -> {e}\n")
            else:
                skip += 1
                log.write(f"DUP: {folder} (target exists)\n")
        
        if (i+1) % 50 == 0:
            print(f"  {i+1}/{len(folders)} ok={ok} skip={skip}")

print(f"Done. Renamed: {ok}, Skipped: {skip}, Noesis fixed: {noesis_fixed}")
