import os, shutil

root = r"E:\[Agalgame"
dst = r"E:\[Agalgame\znewgalgame"

# 22 folders with ZERO exe at any depth (verified with recursive walk)
noexe = [
    "[AUGUST]テーマファイル",
    "[Azarashi Soft Zero]ヤミと祝祭のサンクチュアリ {v21073}",
    "[Azarashi Soft]甜蜜女友 2 +",
    "[CRYSTALiA]4刹那にかける恋はなびSS 撫子とワンルーム",
    "[Cabbage Soft]プリリッコ",
    "[Casket]妖怪烟柳巷",
    "[HARUKAZE]野良与皇女与流浪猫之心 {v18148}",
    "[HARUKAZE]野良与皇女与流浪猫之心2",
    "[Innocent Grey]CHSPAK",
    "[KID]Memories Off 7th fd YubikiriNoKioku FutariNoFuuryuuan",
    "[Liquid]姫と艶欲のインペリウム_ミニサントラ",
    "[MONRA]Spiritual Bond",
    "[Marmalade]drama",
    "[Purple software]purpleハピメア + ハピメア FD",
    "[Purple software]クナド国記 Visual Fan Book[设定集]",
    "[SkyFish poco]星空TeaParty_えくすとら",
    "[Software House Parsley]Image",
    "[Sono Koi, Horyuu ni Tsuki,]这份恋情",
    "[Succulent]月の女、河の天使、神めくとき",
    "[Whirlpool]NEKO-NIN exHeart +PLUS S",
    "[Whirlpool]初情スプリンクル",
    "[Yuzusoft]Empty × Embryo",
]

os.makedirs(dst, exist_ok=True)

moved = 0
for d in noexe:
    src = os.path.join(root, d)
    if os.path.exists(src):
        shutil.move(src, os.path.join(dst, d))
        moved += 1
        print(f"  {d}")
    else:
        print(f"  SKIP: {d}")

print(f"\n{moved}/22 moved to znewgalgame")
