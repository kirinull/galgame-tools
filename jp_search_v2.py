import json, urllib.request, time

VNDB = "https://api.vndb.org/kana/vn"
BGM = "https://api.bgm.tv"

def q_vndb(s):
    try:
        b = json.dumps({"filters":["search","=",s],"fields":"id,title","results":1}).encode()
        r = urllib.request.Request(VNDB, data=b, headers={"Content-Type":"application/json","User-Agent":"DIRECT/1"})
        with urllib.request.urlopen(r, timeout=12) as resp:
            d = json.loads(resp.read())
        rr = d.get("results", [])
        if rr:
            return ("v" + rr[0]["id"], rr[0]["title"])
    except Exception as e:
        pass
    return (None, None)

def q_bgm(s):
    encoded = urllib.request.quote(s.encode("utf-8"))
    url = f"{BGM}/search/subject/{encoded}?type=4&responseGroup=small&max_results=1"
    try:
        r = urllib.request.Request(url, headers={"User-Agent": "PVN/7"})
        with urllib.request.urlopen(r, timeout=12) as resp:
            d = json.loads(resp.read())
        rr = d.get("list", [])
        if rr:
            return (str(rr[0]["id"]), rr[0].get("name_cn", "") or rr[0].get("name", ""))
    except:
        pass
    return (None, None)

JP = {
    "2白刃闪耀": "白刃きらめく恋いろは",
    "3与红叶同在": "紅葉とワンルーム",
    "想谈个恋FD1": "恋愛借りちゃいました FD1",
    "想谈个恋FD2": "恋愛借りちゃいました FD2",
    "想谈个恋本篇": "恋愛借りちゃいました",
    "恋狱月狂病": "カルタグラ",
    "幻圣剑姬": "幻聖剣姫",
    "KIMIKOIFLAG": "君と恋するフラグ",
    "丑小鸭": "みにくいアヒルの子",
    "公主与欲望": "姫と欲望",
    "若能与你相见": "できない私がくり返す",
    "住下体2": "抜きゲー 貧乳",
    "恋爱成双FD2": "フタマタ恋愛",
    "罪ノ光": "罪ノ光ランデヴー",
    "放课后的灰姑娘": "放課後のシンデレラ",
    "妹天堂2": "妹天堂 2",
    "Memories Off 2th": "Memories Off After Rain",
    "Memories Off 3rd Omoide": "想い出にかわる君",
    "Memories Off 3rd squel": "Memories Off After Rain",
    "Memories Off 5th Togireta": "Memories Off とぎれたフィルム",
    "Memories Off 5th encore": "Memories Off 5 encore",
    "Memories Off 6th": "Memories Off 6 T-Wave",
    "Memories Off 7th": "Memories Off ゆびきりの記憶",
    "Memories Off 8th": "Memories Off Innocent Fille",
}

for label, jp in JP.items():
    vid, vt = q_vndb(jp)
    bid, bt = q_bgm(jp)
    v = vid or "----"
    b = bid or "----"
    t = vt or ""
    print(f"{label:30s} VNDB:{v:10s} BGM:{b:8s}")
    time.sleep(0.25)
