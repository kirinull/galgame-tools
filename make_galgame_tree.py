import os

root = r"E:\[Agalgame"
out = r"F:\openhanako\galgame_tree.md"

def tree_children(path, prefix, max_depth, depth, limit=8):
    if depth >= max_depth:
        return []
    try:
        entries = sorted(os.listdir(path))
    except:
        return []
    lines = []
    show = entries[:limit]
    over = len(entries) - limit
    for i, e in enumerate(show):
        full = os.path.join(path, e)
        last = (i == len(show) - 1) and (over == 0)
        conn = "└── " if last else "├── "
        lines.append(prefix + conn + e)
        if os.path.isdir(full):
            ext = "    " if last else "│   "
            lines.extend(tree_children(full, prefix + ext, max_depth, depth + 1, limit))
    if over > 0:
        lines.append(prefix + f"└── ... {over} more files")
    return lines

dirs = sorted([d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d))])

lines = ["# E:\\[Agalgame 文件树", "", f"共 {len(dirs)} 个游戏目录", "", "```"]
lines.append("E:\\\\[Agalgame")

for i, d in enumerate(dirs):
    full = os.path.join(root, d)
    last = (i == len(dirs) - 1)
    conn = "└── " if last else "├── "
    lines.append(conn + d)
    ext = "    " if last else "│   "
    lines.extend(tree_children(full, ext, max_depth=2, depth=1, limit=6))

lines.append("```")

with open(out, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

print(f"Done: {out}")
