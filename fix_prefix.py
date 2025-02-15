import os, shutil
PATH = r"E:\[Agalgame"

# Fix 1: add prefix to 8 extracted games
fixes = {
    "BALDR.HEART": "[Team Baldrhead]BALDR.HEART",
    "BALDRSKYZERO": "[Team Baldrhead]BALDRSKYZERO",
    "BALDRSKY_DIVE": "[Team Baldrhead]BALDRSKY_DIVE",
    "eden PLUS\u3000MOSAIC": "[minori]eden PLUS\u3000MOSAIC",
    "trinoline": "[minori]trinoline",
    "\u590f\u7a7a\u306e\u82f1\u4ed9\u5ea7\uff08\u590f\u7a7a\u306e\u30da\u30eb\u30bb\u30a6\u30b9\uff09":
        "[minori]\u590f\u7a7a\u306e\u82f1\u4ed9\u5ea7\uff08\u590f\u7a7a\u306e\u30da\u30eb\u30bb\u30a6\u30b9\uff09",
    "\u5929\u4f7f\u306e\u65e5\u66dc\u65e5 \u201cef - a fairy tale of the two.\u201d Pleasurable Box":
        "[minori]\u5929\u4f7f\u306e\u65e5\u66dc\u65e5 \u201cef - a fairy tale of the two.\u201d Pleasurable Box",
    "\u6c38\u4e0d\u5e55\u843d\u306e\u524d\u594f\u8a69\uff08\u30bd\u30ec\u30e8\u30ea\u30ce\u524d\u594f\u8a69\uff09":
        "[minori]\u6c38\u4e0d\u5e55\u843d\u306e\u524d\u594f\u8a69\uff08\u30bd\u30ec\u30e8\u30ea\u30ce\u524d\u594f\u8a69\uff09",
}

fixed = 0
for old, new in fixes.items():
    src = os.path.join(PATH, old)
    dst = os.path.join(PATH, new)
    if os.path.isdir(src) and not os.path.isdir(dst):
        os.rename(src, dst)
        print("PREFIX: {} -> {}".format(old[:30], new[:40]))
        fixed += 1
    elif os.path.isdir(dst):
        print("ALREADY: {}".format(new[:50]))
    else:
        print("MISSING: {}".format(old[:30]))

print("\nFixed: {}".format(fixed))
