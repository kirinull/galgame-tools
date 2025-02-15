import json, os, urllib.request, time

proxy = os.environ.get("HTTP_PROXY", "http://127.0.0.1:7897")
urllib.request.install_opener(urllib.request.build_opener(
    urllib.request.ProxyHandler({"http": proxy, "https": proxy})))

VNDB = "https://api.vndb.org/kana/vn"
BGM = "https://api.bgm.tv"

def q_vndb(s):
    try:
        b = json.dumps({"filters":["search","=",s],"fields":"id,title","results":1}).encode()
        r = urllib.request.Request(VNDB, data=b, headers={"Content-Type":"application/json","User-Agent":"XJ/1"})
        with urllib.request.urlopen(r, timeout=10) as resp:
            d = json.loads(resp.read())
        rr = d.get("results", [])
        if rr:
            return ("v" + rr[0]["id"], rr[0]["title"])
    except:
        pass
    return (None, None)

def q_bgm(s):
    try:
        url = BGM + "/search/subject/" + urllib.request.quote(s) + "?type=4&responseGroup=small&max_results=1"
        r = urllib.request.Request(url, headers={"User-Agent": "PVN/6"})
        with urllib.request.urlopen(r, timeout=10) as resp:
            d = json.loads(resp.read())
        rr = d.get("list", [])
        if rr:
            return (str(rr[0]["id"]), rr[0].get("name_cn", "") or rr[0].get("name", ""))
    except:
        pass
    return (None, None)

JP = {
    "2白刃闪耀的恋之旋律": "白刃きらめく恋いろは",
    "3与红叶同在~来自盛夏的某日": "紅葉とワンルーム 盛夏",
    "想谈个恋爱FD1": "恋愛借りちゃいました FD1",
    "想谈个恋爱FD2": "恋愛借りちゃいました FD2",
    "想谈个恋爱本篇": "恋愛借りちゃいました",
    "恋狱月狂病": "カルタグラ",
    "幻圣剑姬圣洁之弧": "幻聖剣姫セイクリッドアーク",
    "KIMIKOIFLAG": "君と恋するフラグ",
    "丑小鸭与文字祸": "みにくいアヒルの子",
    "公主与欲望帝国": "姫と欲望の帝国",
    "若能与你再见苹果妹": "できない私がくり返す",
    "住下体升级岛2": "抜きゲーみたいな島に住んでる貧乳 2",
    "恋爱成双FD2": "フタマタ恋愛 結愛",
    "罪ノ光": "罪ノ光ランデヴー",
    "放课后的灰姑娘女孩": "放課後のシンデレラ",
    "妹天堂2": "妹天堂2",
    "Memories Off 2th sequel": "Memories Off After Rain 想演",
    "Memories Off 3rd Omoide": "想い出にかわる君",
    "Memories Off 3rd squel": "Memories Off After Rain 卒業",
    "Memories Off 5th Togireta": "Memories Off 5 とぎれたフィルム",
    "Memories Off 5th encore": "Memories Off 5 encore",
    "Memories Off 6th T-wave": "Memories Off 6 T-wave",
    "Memories Off 7th Yubikiri": "Memories Off ゆびきりの記憶",
    "Memories Off 8th Innocent": "Memories Off Innocent Fille",
    "White Album2 Special": "WHITE ALBUM2 ミニアフター",
    "White Album": "WHITE ALBUM",
}

results = {}
for label, jp in JP.items():
    vid, vt = q_vndb(jp)
    bid, bt = q_bgm(jp)
    results[label] = {"vndb": vid, "vndb_title": vt, "bgm": bid, "bgm_title": bt}
    v_s = (vid or "----")[:10]
    b_s = (bid or "----")[:8]
    t_s = (vt or "")[:40]
    print(f"{label[:30]:30s} | VNDB:{v_s:10s} | BGM:{b_s:8s} | {t_s}")
    time.sleep(0.3)

# Save results
with open(r"F:\openhanako\galgame_tools\jp_search_results.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

found_v = sum(1 for r in results.values() if r["vndb"])
found_b = sum(1 for r in results.values() if r["bgm"])
print(f"\nVNDB found: {found_v}/{len(results)}")
print(f"BGM found: {found_b}/{len(results)}")
