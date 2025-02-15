"""
potato_uinav_prototype.py
原型：验证 pyautogui + OpenCV 模板匹配自动操控 PotatoVN UI 的可行性

用法：
  python potato_uinav_prototype.py

流程：
  1. 找到 PotatoVN 窗口，激活，截图
  2. 首次运行需手动框选 "None" 模板（鼠标拖拽选择区域，按 Enter 确认）
  3. 用模板匹配找到所有 "None" 搜刮源
  4. 逐个点击 → 选择 Mixed → 滚动 → 重复
  5. 按 Ctrl+C 随时中断

依赖：pyautogui, opencv-python, numpy, PIL
"""
import pyautogui
import cv2
import numpy as np
import time
import os
import sys

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.15

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_PATH = os.path.join(SCRIPT_DIR, "_prototype_none_template.png")
MOUSE_SPEED = 0.3  # pyautogui move duration


def find_potato_window():
    """找到 PotatoVN 窗口，返回 (left, top, width, height) 或 None"""
    windows = pyautogui.getWindowsWithTitle("PotatoVN")
    if not windows:
        windows = pyautogui.getWindowsWithTitle("potato")
    if not windows:
        return None
    w = windows[0]
    # Windows 有隐形边框，实际内容区域略小
    try:
        w.activate()
    except Exception:
        pass
    time.sleep(0.5)
    return (w.left, w.top, w.width, w.height)


def capture_window(region):
    """截取窗口区域"""
    left, top, width, height = region
    # pyautogui 截图区域格式: (left, top, width, height)
    img = pyautogui.screenshot(region=(left, top, width, height))
    return cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)


def interactive_capture_template():
    """
    让用户框选 "None" 文字区域作为模板。
    返回模板 BGR 图像和 (x, y) 偏移。（偏移不重要，matchTemplate 不需要）
    """
    print("\n[模板采集] 请将鼠标移到 PotatoVN 窗口中某个 'None' 文字的左上角，然后按 Enter")
    input("按 Enter 开始记录起始位置...")
    x1, y1 = pyautogui.position()
    print(f"  起始: ({x1}, {y1})")

    print("现在将鼠标移到该 'None' 文字的右下角，然后按 Enter")
    input("按 Enter 记录结束位置...")
    x2, y2 = pyautogui.position()
    print(f"  结束: ({x2}, {y2})")

    # 确保 x1<x2, y1<y2
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1

    w, h = x2 - x1, y2 - y1
    if w < 10 or h < 8:
        print("区域太小，重新采集")
        return interactive_capture_template()

    # 截取模板
    template = pyautogui.screenshot(region=(x1, y1, w, h))
    template_cv = cv2.cvtColor(np.array(template), cv2.COLOR_RGB2BGR)
    cv2.imwrite(TEMPLATE_PATH, template_cv)
    print(f"模板已保存: {TEMPLATE_PATH}")
    return template_cv


def load_or_capture_template():
    """加载已有模板，或交互式采集"""
    if os.path.exists(TEMPLATE_PATH):
        template = cv2.imread(TEMPLATE_PATH)
        h, w = template.shape[:2]
        print(f"加载已有模板 ({w}x{h}): {TEMPLATE_PATH}")
        ans = input("使用此模板？[Y/n] ").strip().lower()
        if ans and ans != 'y':
            return interactive_capture_template()
        return template
    return interactive_capture_template()


def find_all_matches(screenshot, template, threshold=0.75):
    """
    在截图中匹配所有模板位置。
    返回 [(x_center, y_center, confidence), ...] 按 y 排序
    """
    result = cv2.matchTemplate(screenshot, template, cv2.TM_CCOEFF_NORMED)
    locations = np.where(result >= threshold)
    h, w = template.shape[:2]

    # 非极大值抑制：合并重叠的匹配
    matches = []
    for pt in zip(*locations[::-1]):
        matches.append((pt[0] + w // 2, pt[1] + h // 2, result[pt[1], pt[0]]))

    if not matches:
        return []

    # 按 y 排序
    matches.sort(key=lambda m: m[1])

    # 去重：如果两个匹配的水平距离 < w/2 且垂直距离 < h，视为同一行
    deduped = []
    for m in matches:
        too_close = False
        for d in deduped:
            if abs(m[0] - d[0]) < w // 2 and abs(m[1] - d[1]) < h:
                too_close = True
                break
        if not too_close:
            deduped.append(m)

    return deduped


def click_dropdown_and_select(window_left, window_top, match_x, match_y):
    """
    点击搜刮源下拉框，然后选择 Mixed
    match_x, match_y 是窗口内的相对坐标
    """
    abs_x = window_left + match_x
    abs_y = window_top + match_y

    # 点击下拉框
    pyautogui.moveTo(abs_x, abs_y, duration=MOUSE_SPEED)
    pyautogui.click()
    time.sleep(0.4)

    # 下拉菜单应该已弹出。尝试选 Mixed：
    # 策略：键盘输入 "M" 来定位到 Mixed 开头的选项，然后 Enter
    pyautogui.press('m')
    time.sleep(0.15)
    pyautogui.press('enter')
    time.sleep(0.2)


def scroll_list(amount=-3):
    """向下滚动列表"""
    pyautogui.scroll(amount)


def main():
    print("=" * 60)
    print("  PotatoVN UI 操控原型")
    print("  按 Ctrl+C 随时中断")
    print("=" * 60)

    # Step 1: 找窗口
    print("\n[1] 正在定位 PotatoVN 窗口...")
    region = find_potato_window()
    if region is None:
        print("错误: 未找到 PotatoVN 窗口。请确保 PotatoVN 已打开。")
        sys.exit(1)
    left, top, w, h = region
    print(f"  窗口位置: left={left}, top={top}, {w}x{h}")

    # Step 2: 截取窗口
    print("\n[2] 截取窗口...")
    screenshot = capture_window(region)
    print(f"  截图大小: {screenshot.shape[1]}x{screenshot.shape[0]}")

    # Step 3: 加载/采集模板
    print("\n[3] 模板...")
    template = load_or_capture_template()
    th, tw = template.shape[:2]
    print(f"  模板尺寸: {tw}x{th}")

    # Step 4: 匹配
    print("\n[4] 匹配中...")
    matches = find_all_matches(screenshot, template, threshold=0.55)
    print(f"  找到 {len(matches)} 个 'None'")

    if not matches:
        print("  没找到匹配项。尝试滚动后再试...")
        scroll_list(-5)
        time.sleep(0.5)
        screenshot = capture_window(region)
        matches = find_all_matches(screenshot, template, threshold=0.55)
        print(f"  第二次: 找到 {len(matches)} 个")

    if not matches:
        print("  仍未找到。原型结束：可能模板与截图字体不匹配。")
        print("  建议: 重新运行脚本采集新模板，或调整阈值。")
        return

    # 在截图上画标记，保存预览
    preview = screenshot.copy()
    for mx, my, conf in matches:
        cv2.circle(preview, (mx, my), 8, (0, 255, 0), 2)
        cv2.putText(preview, f"{conf:.2f}", (mx + 10, my),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 0), 1)
    preview_path = os.path.join(SCRIPT_DIR, "_prototype_match_preview.png")
    cv2.imwrite(preview_path, preview)
    print(f"  匹配预览已保存: {preview_path}")

    # Step 5: 开始操控
    print("\n[5] 3 秒后开始操控。鼠标将自动移动。")
    print("   请勿移动鼠标，按 Ctrl+C 中止。")
    time.sleep(3)

    try:
        for i, (mx, my, conf) in enumerate(matches):
            print(f"  [{i+1}/{len(matches)}] 点击 ({mx}, {my}) 置信度={conf:.2f}")
            click_dropdown_and_select(left, top, mx, my)
            time.sleep(0.3)

        # 滚动并检查新页面
        print("  当前页面处理完毕，向下滚动...")
        scroll_list(-8)
        time.sleep(0.6)

        # 再次截图匹配
        screenshot2 = capture_window(region)
        matches2 = find_all_matches(screenshot2, template, threshold=0.55)
        print(f"  新页面找到 {len(matches2)} 个 'None'")

        for i, (mx, my, conf) in enumerate(matches2):
            print(f"  [{i+1+len(matches)}/{len(matches)+len(matches2)}] 点击 ({mx}, {my})")
            click_dropdown_and_select(left, top, mx, my)
            time.sleep(0.3)

        print("\n原型运行完毕。")

    except KeyboardInterrupt:
        print("\n\n用户中断。")


if __name__ == "__main__":
    main()
