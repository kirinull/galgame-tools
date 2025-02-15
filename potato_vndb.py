"""PotatoVN VNDB 自动搜刮脚本"""
import os, json, time, urllib.request
import pyautogui
import pywinauto
from pywinauto import Application

# ====== 第一步：抓取 PotatoVN 窗口信息 ======
def find_potatovn():
    """找到 PotatoVN 窗口"""
    windows = pywinauto.findwindows.find_windows(title_re=".*PotatoVN.*")
    if not windows:
        print("未找到 PotatoVN 窗口，请先打开 PotatoVN")
        return None
    hwnd = windows[0]
    app = Application().connect(handle=hwnd)
    dlg = app.window(handle=hwnd)
    print(f"窗口标题: {dlg.window_text()}")
    print(f"窗口大小: {dlg.rectangle()}")
    # 打印控件树
    dlg.print_control_identifiers()
    return dlg

if __name__ == "__main__":
    dlg = find_potatovn()
    if dlg:
        print("\n控件树已打印，请查看上述输出确定 ListView 的 automation_id")
