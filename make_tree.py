import os

root = r"E:\[Agalgame"
out = r"F:\openhanako\galgame_tree.md"

dirs = sorted([d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d)) and d not in ("suip", "znewgalgame")])

lines = ["# E:\\[Agalgame 文件树", "", f"共 {len(dirs)} 个游戏目录", ""]
for i, d in enumerate(dirs, 1):
    lines.append(f"{i}. {d}")

# Also add znewgalgame
zdir = r"E:\[Agalgame\znewgalgame"
if os.path.isdir(zdir):
    zd = sorted(os.listdir(zdir))
    lines.append("")
    lines.append(f"## znewgalgame（{len(zd)} 个）")
    lines.append("")
    for i, d in enumerate(zd, 1):
        lines.append(f"{i}. {d}")

with open(out, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

print(f"Done: {out}")
print(f"Total: {len(dirs)} + {len(zd)} = {len(dirs)+len(zd)}")
