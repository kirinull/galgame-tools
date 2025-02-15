#!/usr/bin/env python3
import json, urllib.request, ssl, time

tests = [
    'Making Lovers FD Vol.02',
    'WHITE ALBUM',
    'WHITE ALBUM 2',
    'アオイトリ',
    'ハピメア',
    '灰色の果実',
]

for title in tests:
    payload = json.dumps({'filters':['search','=',title],'fields':'id,title,developers.name','results':1}).encode()
    req = urllib.request.Request('https://api.vndb.org/kana/vn', data=payload,
        headers={'Content-Type':'application/json','User-Agent':'Test/1'})
    ctx = ssl.create_default_context()
    try:
        with urllib.request.urlopen(req, timeout=10, context=ctx) as resp:
            result = json.loads(resp.read().decode('utf-8'))
        if result.get('results'):
            r = result['results'][0]
            devs = [d['name'] for d in r.get('developers',[])]
            print(f"{title} -> v{r['id']} / {r['title']} / {devs}")
        else:
            print(f"{title} -> NO RESULT")
    except Exception as e:
        print(f"{title} -> ERROR: {e}")
    time.sleep(0.4)
