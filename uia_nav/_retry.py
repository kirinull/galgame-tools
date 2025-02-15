import json, requests, os
API = "https://api.vndb.org/kana/vn"
PXY = {"http": "http://127.0.0.1:7897", "https": "http://127.0.0.1:7897"}
SCRIPT = os.path.dirname(os.path.abspath(__file__))

retry_ids = ["v36615", "v17843", "v60663", "v55370", "v1141", "v1755", "v1174", "v19785"]

for vid in retry_ids:
    body = {"filters": ["id", "=", vid], "results": 1,
            "fields": "id, title, developers.name"}
    try:
        r = requests.post(API, json=body, proxies=PXY, timeout=15,
                          headers={"Content-Type": "application/json"})
        if r.status_code == 200:
            rr = r.json().get("results", [])
            if rr:
                d = rr[0].get("developers", [{}])[0] if rr[0].get("developers") else {}
                print(f"  {vid}: {d.get('name','')[:20]} | {rr[0].get('title','')[:50]}")
            else:
                print(f"  {vid}: VNDB无记录")
        else:
            print(f"  {vid}: HTTP {r.status_code}")
    except Exception as e:
        print(f"  {vid}: {e}")
