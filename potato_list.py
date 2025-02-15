"""读取 PotatoVN 游戏列表 + 查找搜刮源为空的游戏"""
import uiautomation as auto
import json, time, urllib.request

VNDB_API = "https://api.vndb.org/kana/vn"

def get_potato_list():
    potato = auto.WindowControl(searchDepth=1, Name="PotatoVN")
    if not potato.Exists(3):
        print("PotatoVN 未运行")
        return []
    
    # 找到游戏列表 ListControl
    list_ctrl = potato.ListControl(searchDepth=5)
    if not list_ctrl.Exists(1):
        print("未找到游戏列表控件")
        return []
    
    # 获取所有列表项
    items = list_ctrl.GetChildren()
    print(f"找到 {len(items)} 个列表项")
    
    # 读取每个项的信息
    games = []
    for i, item in enumerate(items[:10]):  # 先看前10个
        print(f"\n--- 项 {i} ---")
        print(f"  Type: {item.ControlTypeName}")
        print(f"  Name: {item.Name}")
        print(f"  Rect: {item.BoundingRectangle}")
        
        # 尝试获取子控件
        try:
            children = item.GetChildren()
            for child in children:
                txt = child.Name or ""
                if txt:
                    print(f"    [{child.ControlTypeName}] {txt[:60]}")
        except:
            pass
        
        if i >= 10:
            break
    
    return items

if __name__ == "__main__":
    get_potato_list()
