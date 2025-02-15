import os, shutil
root = r"F:/openhanako"

# Galgame / PotatoVN related
galgame = [
    "check_export.py","check_nested.py","cleanup_frags.py","fix_prefix.py",
    "nested_game_extract.log","nested_game_extract.py","nested_game_reverse.py","nested_reverse.py",
    "potato_batch_vndb.py","potato_data.py","potato_fill_all.py","potato_list.py",
    "potato_sync_vndb.py","potato_uia.py","potato_vndb.py",
    "promote_games.py","scan_all_v2.py",
    "vndb_deep.py","vndb_deep2.py","vndb_final.py","vndb_phase2.py","vndb_r3.py",
    "vndb_rename_v2.py","vndb_supersearch.py","vndb_test_quick.py","znew_vndb.py",
    "vndb_failures.txt","vndb_rename_v2.txt","rename_plan.txt",
    "potatovn_manual.md","galgame_tree.md","make_tree.py",
]

# Experiment files
experiments = [
    "experiment2_part1_cubic.m","experiment2_part2_quintic.m",
]

dst_g = os.path.join(root, "galgame_tools")
dst_e = os.path.join(root, "experiments")
os.makedirs(dst_g, exist_ok=True)
os.makedirs(dst_e, exist_ok=True)

for f in galgame:
    src = os.path.join(root, f)
    if os.path.exists(src):
        shutil.move(src, os.path.join(dst_g, f))
        print(f"  -> galgame_tools/{f}")

for f in experiments:
    src = os.path.join(root, f)
    if os.path.exists(src):
        shutil.move(src, os.path.join(dst_e, f))
        print(f"  -> experiments/{f}")

# Remove temp files
temp_files = [
    os.path.join(root, "$null"),
    os.path.join(root, "~$2_实验报告_完整版.docx"),
]
for f in temp_files:
    try:
        os.remove(f)
        print(f"  removed: {os.path.basename(f)}")
    except FileNotFoundError:
        pass
    except Exception as e:
        print(f"  skip: {os.path.basename(f)} ({e})")

print("done")
