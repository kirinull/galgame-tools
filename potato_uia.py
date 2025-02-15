"""诊断 PotatoVN UI Automation 树"""
import uiautomation as auto

# 找到 PotatoVN 窗口
potato = auto.WindowControl(searchDepth=1, Name="PotatoVN")
if not potato.Exists(3):
    print("PotatoVN 未运行")
    exit()

print(f"窗口: {potato.Name}")
print(f"位置: {potato.BoundingRectangle}")

# 递归打印控件树（深度限制）
def print_tree(control, depth=0, max_depth=4):
    if depth > max_depth:
        return
    indent = "  " * depth
    name = control.Name or ""
    ctype = control.ControlTypeName or ""
    auto_id = control.AutomationId or ""
    rect = control.BoundingRectangle
    text = ""
    # 跳过太小的控件
    if rect and rect.width() < 20 and rect.height() < 20:
        if depth > 2:
            return
    info = f"{ctype} Name='{name[:40]}' AutoId='{auto_id[:30]}'"
    if rect:
        info += f" rect=({rect.left},{rect.top},{rect.right},{rect.bottom})"
    print(indent + info)
    
    try:
        children = control.GetChildren()
        for child in children:
            print_tree(child, depth + 1, max_depth)
    except:
        pass

print_tree(potato)
