#!/usr/bin/env python3
"""撤销嵌套游戏提取"""
import shutil, os

PATH = r"E:\[Agalgame"
reverse = [
    ("[FlyingShine Kotobuki]G线上的魔王", "[FlyingShine Kotobuki]minori", "G线上的魔王"),
    ("[FlyingShine Kotobuki]罪ノ光ランデヴー", "[FlyingShine Kotobuki]minori", "罪ノ光ランデヴー"),
    ("[Nekoday]Christmas Tina 泡沫冬景", "[Nekoday]ShinjukuSoumei", "Christmas Tina 泡沫冬景"),
    ("[SukeraSomero]一生推不如一生恋~love or die~", "[SukeraSomero]一生推不如一生恋", "一生推不如一生恋~love or die~"),
    ("[Yuukari Soft]夏梦渚", "[Yuukari Soft]KANADE", "夏梦渚"),
    ("[Purple software]ハピメア", "[Purple software]purpleハピメア + ハピメア FD", "ハピメア"),
    ("[Purple software]ハピメアＦＤ", "[Purple software]purpleハピメア + ハピメア FD", "ハピメアＦＤ"),
    ("[Azarashi Soft Zero]ヤミと祝祭のサンクチュアリ", "[Azarashi Soft Zero]ヤミと祝祭のサンクチュアリ {v21073}", "ヤミと祝祭のサンクチュアリ"),
    ("[Casket]妖怪烟柳巷～机关侍女的旧日谈～", "[Casket]妖怪烟柳巷", "妖怪烟柳巷～机关侍女的旧日谈～"),
    ("[HARUKAZE]野良与皇女与流浪猫之心", "[HARUKAZE]野良与皇女与流浪猫之心 {v18148}", "野良与皇女与流浪猫之心"),
    ("[RASK]Re：LieF ～给挚爱的你～／Re：LieF ～献给亲爱的你～", "[RASK]Re：LieF_", "Re：LieF ～给挚爱的你～／Re：LieF ～献给亲爱的你～"),
    ("[SkyFish poco]星空TeaPartyえくすとら", "[SkyFish poco]星空TeaParty_えくすとら", "星空TeaPartyえくすとら"),
    ("[Sono Koi, Horyuu ni Tsuki,]这份恋情、予以保留、情人节小剧场", "[Sono Koi, Horyuu ni Tsuki,]这份恋情", "这份恋情、予以保留、情人节小剧场"),
    ("[Sono Koi, Horyuu ni Tsuki,]这份恋情、予以保留、游园会（その恋、保留につき、ガーデンパーティー）", "[Sono Koi, Horyuu ni Tsuki,]这份恋情", "这份恋情、予以保留、游园会（その恋、保留につき、ガーデンパーティー）"),
    ("[Sono Koi, Horyuu ni Tsuki,]这份恋情、予以保留、（その恋、保留につき、）", "[Sono Koi, Horyuu ni Tsuki,]这份恋情", "这份恋情、予以保留、（その恋、保留につき、）"),
    ("[Sono Koi, Horyuu ni Tsuki,]这份恋情、暂时待定、", "[Sono Koi, Horyuu ni Tsuki,]这份恋情", "这份恋情、暂时待定、"),
    ("[Sono Koi, Horyuu ni Tsuki,]这份恋情、暂时待定、 情人节小剧场Z", "[Sono Koi, Horyuu ni Tsuki,]这份恋情", "这份恋情、暂时待定、 情人节小剧场Z"),
    ("[Sono Koi, Horyuu ni Tsuki,]这份恋情、迎来終焉。", "[Sono Koi, Horyuu ni Tsuki,]这份恋情", "这份恋情、迎来終焉。"),
    ("[Sono Koi, Horyuu ni Tsuki,]这份恋情、迎来終焉。情人节小剧场X", "[Sono Koi, Horyuu ni Tsuki,]这份恋情", "这份恋情、迎来終焉。情人节小剧场X"),
    ("[Succulent]mekutoki", "[Succulent]月の女、河の天使、神めくとき", "mekutoki"),
    ("[Whirlpool]NEKO-NIN exHeart +PLUS Saiha", "[Whirlpool]NEKO-NIN exHeart +PLUS S", "NEKO-NIN exHeart +PLUS Saiha"),
    ("[Whirlpool]初情スプリンクル(Claude-3-5-sonnet AI)", "[Whirlpool]初情スプリンクル", "初情スプリンクル(Claude-3-5-sonnet AI)"),
    ("[Azarashi Soft]amakano2plus_chs", "[Azarashi Soft]甜蜜女友 2 +", "amakano2plus_chs"),
]

for name, parent, child in reverse:
    src = os.path.join(PATH, name)
    dst = os.path.join(PATH, parent, child)
    if os.path.isdir(src):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if not os.path.exists(dst):
            shutil.move(src, dst)
            print(f"REVERSED: {name} -> {parent}/{child}")
print('Done.')
