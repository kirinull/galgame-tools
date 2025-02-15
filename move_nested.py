import os, shutil, json

root = r"E:\[Agalgame"
dst = r"E:\[Agalgame\znewgalgame"

nested_move = [
    "[Cabbage Soft]霞流宝石心 -壮志凌云振寰宇-",
    "[CRYSTALiA]しおんとワンルーム -絆きらめく恋いろはSS-",
    "[CRYSTALiA]椿とワンルーム -絆きらめく恋いろはSS-",
    "[CRYSTALiA]絆きらめく恋いろは －椿恋歌－",
    "[ensemble]寄宿少女的誓约与魔法",
    "[Fairytale]夏日恋情和芽衣在乡下度过的暑假",
    "[Favorite]樱花，萌放",
    "[Goku-Fero]百合少女撮影プレイ",
    "[Hyperiyon]カラホワ Karahowa",
    "[Liquid]聖奴隷学園3",
    "[ORCSOFT]催眠日記",
    "[Purple software]为与明日君相逢",
    "[SEEC Inc.]Yotsume God -Reunion-",
    "[tone work's]逢在明月映照的彼岸",
    "[Whirlpool]NEKO-NIN exHeart",
    "[Whirlpool]NEKO-NIN exHeart +PLUS Nachi",
    "[Whirlpool]NEKO-NIN exHeart 2",
    "[Whirlpool]NEKO-NIN exHeart 2 Love +PLUS",
    "[Whirlpool]NEKO-NIN exHeart 3",
    "[Yuzusoft]天神乱漫 LUCKY or UNLUCKY",
]

os.makedirs(dst, exist_ok=True)
log = {}
for d in nested_move:
    src = os.path.join(root, d)
    tgt = os.path.join(dst, d)
    if os.path.exists(src):
        shutil.move(src, tgt)
        log[d] = "ok"
        print(f"  {d}")
    else:
        log[d] = "missing"
        print(f"  SKIP: {d}")

n = sum(1 for v in log.values() if v == "ok")
print(f"\n{n}/{len(nested_move)} moved")

with open(r"F:\openhanako\galgame_tools\nested_move_log.json", "w", encoding="utf-8") as f:
    json.dump(log, f, ensure_ascii=False, indent=2)
