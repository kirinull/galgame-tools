import json, urllib.request, time

VNDB = "https://api.vndb.org/kana/vn"

checks = {
    "YARISUTEMESUBUTA v4.00": "yarisute mesubuta",
    "天川紗雪と屋敷の九怪奇": "amakawa sayuki",
    "古色迷宮轮舞曲": "furuiro meikyuu rondo",
    "七之不思议终结之时": "nanatsu no fushigi",
    "幻圣剑姬圣洁之弧": "幻圣剑姬",
    "恥辱連鎖": "chijoku rensa",
    "双子睡眠すやすやえっち": "futago suimin",
    "Future Radio-PC": "future radio",
    "KissMeEverydaylolita": "kiss me everyday",
    "因为妹妹太受欢迎了糟糕了": "imouto ga ninkimono",
    "五分钟的邂逅": "go funkan no kaikou",
    "青少年药物妄想杀人事件": "yakubutsu mousou",
    "异次元屋敷怪异录": "ijigen yashiki",
    "mages_since": "mages since",
    "onichancontinu": "onichan continu",
}

for key, search in checks.items():
    try:
        body = json.dumps({"filters": ["search", "=", search], "fields": "title,developers.name", "results": 3})
        req = urllib.request.Request(VNDB, data=body.encode(), headers={"Content-Type": "application/json", "User-Agent": "Vfy/1"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            d = json.loads(resp.read())
        rr = d.get("results", [])
        if rr:
            for x in rr[:2]:
                devs = x.get("developers", [])
                dev = devs[0]["name"] if devs else "?"
                title = x.get("title", "?")
                print("{:30s} -> {:35s} [{}]".format(key[:30], title[:35], dev))
        else:
            print("{:30s} -> NOT FOUND".format(key[:30]))
    except Exception as e:
        print("{:30s} -> ERR: {}".format(key[:30], str(e)[:30]))
    time.sleep(0.4)
