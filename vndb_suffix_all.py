"""Direct VNDB API query for all 440 game folders, ignore JSON."""
import os, re, json, urllib.request, time

root = r"E:\[Agalgame"
VNDB = "https://api.vndb.org/kana/vn"

def clean_name(name):
    """Strip [company] prefix, {vXXXXX} suffix, version tags"""
    n = re.sub(r"^\[.*?\]\s*", "", name)
    n = re.sub(r"\s*\{v\d+\}$", "", n)
    n = n.strip()
    return n

def search_vndb(title, attempt=0):
    """Try VNDB API, return (vid, title) or None"""
    if attempt > 2:
        return None
    
    # Clean further for search
    s = re.sub(r"\s*(v\d+[._]\d+|Ver[\d.]+|ver[\d.]+).*", "", title)
    s = re.sub(r"（.*?）", "", s)
    s = re.sub(r"\s+", " ", s).strip()[:50]
    
    if len(s) < 3:
        return None
    
    for _ in range(2):
        try:
            body = json.dumps({
                "filters": ["search", "=", s],
                "fields": "id,title",
                "results": 1
            }).encode()
            req = urllib.request.Request(VNDB, data=body,
                headers={"Content-Type": "application/json", "User-Agent": "VNDBSuffix/1"})
            with urllib.request.urlopen(req, timeout=15) as resp:
                d = json.loads(resp.read())
            results = d.get("results", [])
            if results:
                return ("v" + results[0]["id"], results[0]["title"])
        except:
            time.sleep(1)
    
    # Retry with shorter search term
    if attempt == 0:
        # Try first meaningful word
        parts = [p for p in re.split(r"[\s/／]+", s) if len(p) > 2 and not re.match(r"^[vV]\d", p)]
        if parts:
            r = search_vndb(parts[0], attempt=1)
            if r:
                return r
        # Try without numbers
        without_num = re.sub(r"\d+", "", s).strip()
        if len(without_num) > 3:
            return search_vndb(without_num, attempt=2)
    
    return None

dirs = [d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d)) and d not in ("suip", "znewgalgame")]

found = 0
failed = 0

for d in sorted(dirs):
    clean = clean_name(d)
    result = search_vndb(clean)
    
    if result:
        vid, vtitle = result
        # Build new name: strip old suffix if any
        base = re.sub(r"\s*\{v\d+\}$", "", d)
        new_name = base + " {" + vid + "}"
        
        if d != new_name:
            src = os.path.join(root, d)
            dst = os.path.join(root, new_name)
            try:
                os.rename(src, dst)
                found += 1
                print(f"  {vid}: {clean[:30]:30s} -> {vtitle[:40]}")
            except Exception as e:
                failed += 1
                print(f"  ERR: {clean[:30]} ({e})")
        else:
            found += 1
            print(f"  OK:  {vid}: {clean[:30]} (already named)")
    else:
        failed += 1
        print(f"  FAIL: {clean[:50]}")
    
    time.sleep(0.25)

print(f"\nFound: {found}, Failed: {failed}")
