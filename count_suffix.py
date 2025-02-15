import os, re
root = r"E:\[Agalgame"
all_d = [d for d in os.listdir(root) if os.path.isdir(os.path.join(root,d)) and d not in ("suip","znewgalgame")]
has = sum(1 for d in all_d if re.search(r"\{v\d+\}$", d))
print(f"{has}/{len(all_d)}")
