import os, json

root = r"E:\[Agalgame"

noexe = []
for d in sorted(os.listdir(root)):
    p = os.path.join(root, d)
    if os.path.isdir(p) and d not in ("suip", "znewgalgame"):
        has = any(f.lower().endswith(".exe") for f in os.listdir(p) if os.path.isfile(os.path.join(p, f)))
        if not has:
            noexe.append(d)

print(f"顶层无exe: {len(noexe)}")
print()

types = {"子目录有exe": [], "深层有exe": [], "完全没有exe": []}

for d in noexe:
    p = os.path.join(root, d)
    exes = []
    for rd, dirs, files in os.walk(p):
        for f in files:
            if f.lower().endswith(".exe"):
                exes.append((rd, f))
        if exes:
            break
    if exes:
        exe_path, exe_name = exes[0]
        rel = os.path.relpath(exe_path, p)
        if rel == ".":
            cat = "子目录有exe"
        else:
            cat = "深层有exe"
        print(f"  ✓ {d}")
        print(f"    → {rel}\\{exe_name}")
    else:
        print(f"  ✗ {d}")
        types["完全没有exe"].append(d)

print(f"\n---")
print(f"有exe（子目录内）: {len(types['子目录有exe']) + len(types['深层有exe'])}")
print(f"完全没有exe: {len(types['完全没有exe'])}")
