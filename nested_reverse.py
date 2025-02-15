#!/usr/bin/env python3
"""撤销嵌套游戏提取"""
import shutil, os

PATH = r"E:\[Agalgame"
REVERSE = [
    ("eden PLUS＋MOSAIC", "[FlyingShine Kotobuki]minori/eden PLUS＋MOSAIC"),
    ("trinoline", "[FlyingShine Kotobuki]minori/trinoline"),
    ("夏空的英仙座（夏空のペルセウス）", "[FlyingShine Kotobuki]minori/夏空的英仙座（夏空のペルセウス）"),
    ("永不落幕的前奏诗（ソレヨリノ前奏詩）", "[FlyingShine Kotobuki]minori/永不落幕的前奏诗（ソレヨリノ前奏詩）"),
    ("BALDR.HEART", "[Team Baldrhead]BALDR/BALDR.HEART"),
    ("BALDRSKYZERO", "[Team Baldrhead]BALDR/BALDRSKYZERO"),
    ("BALDRSKY_DIVE", "[Team Baldrhead]BALDR/BALDRSKY_DIVE"),
]

for name, src_rel in REVERSE:
    src = os.path.join(PATH, name)
    dst = os.path.join(PATH, src_rel)
    if os.path.isdir(src) and not os.path.exists(dst):
        shutil.move(src, dst)
        print(f"REVERSED: {name} -> {src_rel}")
print("Done.")
