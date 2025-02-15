import os, shutil

PATH = r"E:\[Agalgame"

promoted = 0
for g in sorted(os.listdir(PATH)):
    gfull = os.path.join(PATH, g)
    if not os.path.isdir(gfull) or not g.startswith("["):
        continue
    if g == "[ROOT]安装文件备份":
        continue  # skip non-game
    
    # Any EXE at root?
    try:
        root_files = os.listdir(gfull)
    except:
        continue
    root_exe = any(f.lower().endswith(".exe") and os.path.isfile(os.path.join(gfull, f)) for f in root_files)
    if root_exe:
        continue  # already good
    
    # Find subfolder with EXE
    for s in root_files:
        sfull = os.path.join(gfull, s)
        if not os.path.isdir(sfull):
            continue
        try:
            s_files = os.listdir(sfull)
        except:
            continue
        s_exe = any(f.lower().endswith(".exe") for f in s_files)
        if not s_exe:
            continue
        
        # Promote: move all files/dirs from subfolder to parent
        moved = 0
        for item in s_files:
            item_src = os.path.join(sfull, item)
            item_dst = os.path.join(gfull, item)
            if os.path.exists(item_dst):
                continue  # conflict, skip
            shutil.move(item_src, item_dst)
            moved += 1
        
        # Remove now-empty subfolder
        try:
            os.rmdir(sfull)
        except:
            pass
        
        if moved > 0:
            print("PROMOTED: {}/{} ({} files)".format(g[:40], s[:30], moved))
            promoted += 1

print("\nPromoted: {}".format(promoted))
