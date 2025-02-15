#!/usr/bin/env python3
"""提取嵌套游戏到根目录 + [会社]前缀 — 可撤销"""
import os, re, shutil

PATH = r"E:\[Agalgame"
LOG = r"F:\openhanako\nested_game_extract.log"

# 过滤关键词：补丁、备份、crack、DirectX 等非游戏
SKIP_KW = [
    "补丁", "备份", "crack", "DirectX", "directx", "tool", "UIF",
    "update", "Codec", "K-Lite", "原版", "免DVD", "修正", "汉化",
    "パッチ", "特典SP", "updchk", "launch",
]

def is_skip(name):
    low = name.lower()
    if name.startswith("#"): return True
    if name.startswith("[CLOCKUP]"): return True  # crack
    if name.startswith("[Eushully]"): return True  # guide
    if name.startswith("[Liar-soft]"): return True
    if name.startswith("[Meteor]"): return True
    if name.startswith("[Harmorise]"): return True
    if name in ("data", "game", "sdb", "Backup", "原版备份", "修正补丁",
                "tool", "launch", "UIF（备）", "共通线汉化补丁",
                "补丁＆附件", "安装文件备份", "Save", "savedata"):
        return True
    for kw in SKIP_KW:
        if kw in name:
            return True
    return False

# 从扫描结果手工整理：所有含 EXE 的游戏子文件夹
# 格式：(父文件夹, 子文件夹名, EXE数量)
NESTED_RAW = [
    # === 独立游戏（不同名）===
    ("[FlyingShine Kotobuki]minori", "G线上的魔王", 3),
    ("[FlyingShine Kotobuki]minori", "罪ノ光ランデヴー", 3),
    ("[Nekoday]ShinjukuSoumei", "Christmas Tina 泡沫冬景", 1),
    ("[SukeraSomero]一生推不如一生恋", "一生推不如一生恋~love or die~", 5),
    ("[Yuukari Soft]KANADE", "夏梦渚", 2),
    ("[Purple software]purpleハピメア + ハピメア FD", "ハピメア", 9),
    ("[Purple software]purpleハピメア + ハピメア FD", "ハピメアＦＤ", 11),

    # === 同名嵌套（一层壳）===
    ("[AKABEiSOFT3]思影", "思影", 3),
    ("[AKABEiSOFT3]若能与你再次相见／苹果妹", "【PC硬盘】若能与你再次相见／苹果妹", 5),
    ("[AKABEiSOFT3]魔法星奏", "魔法星奏", 3),
    ("[ALcot]cloverdays plus", "【PC硬盘】cloverdays plus", 3),
    ("[AUGUST]千之刃涛，桃花染之皇姬 - 柳暗花明", "千之刃涛，桃花染之皇姬 - 柳暗花明", 7),
    ("[Azarashi Soft Zero]ヤミと祝祭のサンクチュアリ {v21073}", "ヤミと祝祭のサンクチュアリ", 1),
    ("[Black Cyc]SaDistic BlooD", "sdb", 3),
    ("[CUBE]海与雪的青蓝色", "launch", 1),
    ("[Cabbage Soft]あまいろショコラータ３", "あまいろショコラータ３", 4),
    ("[Cabbage Soft]霞流宝石心 -壮志凌云振寰宇-", "霞流宝石心 -壮志凌云振寰宇-", 4),
    ("[Casket]妖怪烟柳巷", "妖怪烟柳巷～机关侍女的旧日谈～", 3),
    ("[Fairytale]夏日恋情和芽衣在乡下度过的暑假", "夏日恋情和芽衣在乡下度过的暑假", 4),
    ("[HARUKAZE]野良与皇女与流浪猫之心 {v18148}", "野良与皇女与流浪猫之心", 1),
    ("[HARUKAZE]野良与皇女与流浪猫之心2 {v19841}", "game", 1),
    ("[HULOTTE ROI]心之形 心之色 心之声", "launch", 1),
    ("[Hyperiyon]カラホワ Karahowa", "カラホワ Karahowa", 3),
    ("[Miel]Friend to Lover", "Friend to Lover", 6),
    ("[Navel]我们没有翅膀Ver3.1", "我们没有翅膀Ver3.1", 3),
    ("[Noesis]雨恋", "雨恋", 1),
    ("[OverFlowers]若生命于明日落幕", "若生命于明日落幕", 1),
    ("[PULLTOP]昔日旅人、余生相携", "【PC硬盘】昔日旅人、余生相携", 4),
    ("[Propeller]A Tithe in Blood", "A Tithe in Blood", 1),
    ("[Purple software]月乡幽灵（ムーン・ゴースト）", "月乡幽灵（ムーン・ゴースト）", 5),
    ("[RASK]Re：LieF_", "Re：LieF ～给挚爱的你～／Re：LieF ～献给亲爱的你～", 1),
    ("[Sage]少女の道草～放課後裏倶楽部～", "少女の道草～放課後裏倶楽部～", 1),
    ("[Sage]少女の道草～裏コミケ編～", "少女の道草～裏コミケ編～", 1),
    ("[SkyFish poco]星空TeaParty_えくすとら", "星空TeaPartyえくすとら", 5),
    ("[Sono Koi, Horyuu ni Tsuki,]这份恋情", "这份恋情、予以保留、情人节小剧场", 1),
    ("[Sono Koi, Horyuu ni Tsuki,]这份恋情", "这份恋情、予以保留、游园会（その恋、保留につき、ガーデンパーティー）", 1),
    ("[Sono Koi, Horyuu ni Tsuki,]这份恋情", "这份恋情、予以保留、（その恋、保留につき、）", 1),
    ("[Sono Koi, Horyuu ni Tsuki,]这份恋情", "这份恋情、暂时待定、", 1),
    ("[Sono Koi, Horyuu ni Tsuki,]这份恋情", "这份恋情、暂时待定、 情人节小剧场Z", 1),
    ("[Sono Koi, Horyuu ni Tsuki,]这份恋情", "这份恋情、迎来終焉。", 1),
    ("[Sono Koi, Horyuu ni Tsuki,]这份恋情", "这份恋情、迎来終焉。情人节小剧场X", 1),
    ("[SukeraSomero]一生推不如一生恋", "一生推不如一生恋", 1),
    ("[Succulent]月の女、河の天使、神めくとき", "mekutoki", 2),
    ("[Whirlpool]NEKO-NIN exHeart", "NEKO-NIN exHeart", 2),
    ("[Whirlpool]NEKO-NIN exHeart +PLUS Nachi", "NEKO-NIN exHeart +PLUS Nachi", 2),
    ("[Whirlpool]NEKO-NIN exHeart +PLUS S", "NEKO-NIN exHeart +PLUS Saiha", 2),
    ("[Whirlpool]NEKO-NIN exHeart 2", "NEKO-NIN exHeart 2", 2),
    ("[Whirlpool]NEKO-NIN exHeart 2 Love +PLUS", "NEKO-NIN exHeart 2 Love +PLUS", 2),
    ("[Whirlpool]NEKO-NIN exHeart 3", "NEKO-NIN exHeart 3", 2),
    ("[Whirlpool]初情スプリンクル", "初情スプリンクル(Claude-3-5-sonnet AI)", 6),
    ("[Yuzusoft]LimeLight Lemonade Jam", "LimeLight Lemonade Jam", 5),
    ("[Yuzusoft]DRACU-RIOT", "KR DRACU-RIOT! 汉化", 2),
    ("[ensemble]寄宿少女的誓约与魔法", "寄宿少女的誓约与魔法", 4),
    ("[minori]少女与野兽", "【PC硬盘】少女与野兽", 2),
    ("[sprite]《苍蓝彼端的四重奏 完备版／蒼色天穹上的Four Rhythm Perfect Edition》简繁汉化双版本", "tool", 1),
    ("[uvken]眼眸之城与梦境少女 官方中文版 V1.01", "[UVKen] 眼眸之城与梦境少女 官方中文版 V1.01", 2),
    ("[Azarashi Soft]甜蜜女友 2 +", "amakano2plus_chs", 1),
    ("[Madosoft]ハミダシクリエイティブ凸", "hamidashitotsu汉化正式版V1.0", 1),
    ("[にゅう工房]YARISUTEMESUBUTA v4.00", "data", 1),
]

reversed_ops = []
done = 0
skip = 0

with open(LOG, "w", encoding="utf-8") as log:
    for parent, child, exe_count in NESTED_RAW:
        if is_skip(child):
            log.write(f"SKIP (patch/tool): {parent}/{child}\n")
            skip += 1
            continue

        src = os.path.join(PATH, parent, child)
        if not os.path.isdir(src):
            log.write(f"SKIP (not found): {parent}/{child}\n")
            skip += 1
            continue

        # Extract company from parent
        m = re.match(r'^\[(.+?)\]', parent)
        co = m.group(1) if m else "?"
        
        # Clean child name for destination
        clean = child.strip()
        clean = re.sub(r'^【[^】]*】\s*', '', clean)
        clean = re.sub(r'^\[.*?\]\s*', '', clean)
        if clean != child:
            child_display = clean
        else:
            child_display = child
        
        new_name = f"[{co}]{child_display}"
        dst = os.path.join(PATH, new_name)

        if os.path.exists(dst):
            log.write(f"SKIP (dup): {new_name}\n")
            skip += 1
            continue

        shutil.move(src, dst)
        reversed_ops.append((new_name, parent, child))
        log.write(f"MOVE: {parent}/{child}  ->  {new_name}\n")
        print(f"OK: [{co}]{child_display[:50]}")
        done += 1

    # Also handle sprite's special case
    # [sprite]苍蓝彼方四重奏本体+extra1，2/ has 3 separate games
    sprite_parent = "[sprite]苍蓝彼方四重奏本体+extra1，2"
    sprite_path = os.path.join(PATH, sprite_parent)
    sprite_children = [
        "《苍蓝彼端的四重奏 完备版／蒼色天穹上的Four Rhythm Perfect Edition》简繁汉化双版本",
        "《苍蓝彼端的四重奏》 Extra1",
        "《苍蓝彼端的四重奏》 EXTRA2（蒼の彼方のフォーリズム EXTRA2）",
    ]
    if os.path.isdir(sprite_path):
        for sch in sprite_children:
            src = os.path.join(sprite_path, sch)
            clean = sch.strip()
            new_name = f"[sprite]{clean}"
            dst = os.path.join(PATH, new_name)
            if os.path.isdir(src) and not os.path.exists(dst):
                shutil.move(src, dst)
                reversed_ops.append((new_name, sprite_parent, sch))
                log.write(f"MOVE: {sprite_parent}/{sch}  ->  {new_name}\n")
                print(f"OK: [sprite]{clean[:50]}")
                done += 1

    print(f"\nExtracted: {done}, Skipped: {skip}")
    
    # Write reverse script
    rev_path = r"F:\openhanako\nested_game_reverse.py"
    with open(rev_path, "w", encoding="utf-8") as r:
        r.write("#!/usr/bin/env python3\n")
        r.write('"""撤销嵌套游戏提取"""\n')
        r.write("import shutil, os\n\n")
        r.write('PATH = r"E:\[Agalgame"\n')
        r.write("reverse = [\n")
        for name, parent, child in reversed_ops:
            r.write(f'    ("{name}", "{parent}", "{child}"),\n')
        r.write("]\n\n")
        r.write("for name, parent, child in reverse:\n")
        r.write("    src = os.path.join(PATH, name)\n")
        r.write("    dst = os.path.join(PATH, parent, child)\n")
        r.write("    if os.path.isdir(src):\n")
        r.write("        os.makedirs(os.path.dirname(dst), exist_ok=True)\n")
        r.write("        if not os.path.exists(dst):\n")
        r.write("            shutil.move(src, dst)\n")
        r.write('            print(f"REVERSED: {name} -> {parent}/{child}")\n')
        r.write("print('Done.')\n")

    print(f"\nLog:     {LOG}")
    print(f"Reverse: {rev_path}")
    print("撤销: python F:\\openhanako\\nested_game_reverse.py")
