"""读取 PotatoVN 游戏数据：名称、搜刮源、ID"""
import uiautomation as auto

potato = auto.WindowControl(searchDepth=1, Name="PotatoVN")
if not potato.Exists(3):
    print("PotatoVN 未运行")
    exit()

list_ctrl = potato.ListControl(searchDepth=5)
items = list_ctrl.GetChildren()

print(f"总列表项: {len(items)}")
print()

for i, item in enumerate(items):
    if item.ControlTypeName != "ListItemControl":
        continue
    
    # 获取所有 TextControl 子控件
    texts = []
    for child in item.GetChildren():
        if child.ControlTypeName == "TextControl":
            texts.append(child.Name)
    
    # texts 通常顺序: [游戏名, 路径..., 搜刮源, ID值, 按钮]
    # 找到关键值
    path = ""
    source = ""
    vndb_id = ""
    
    for t in texts:
        if t.startswith("E:") or t.startswith("C:") or t.startswith("D:"):
            path = t
        elif t == "暂无" or t == "None" or t == "":
            # 可能是搜刮源或ID的值
            pass
    
    # 简化：打印所有 text
    print(f"--- 游戏 {i} ---")
    for j, t in enumerate(texts):
        print(f"  [{j}] {t[:80]}")
    
    if i >= 15:
        break
