"""
probe.py — PotatoVN UIA 控件树诊断工具

用法:
  python probe.py

输出: 控件树结构、ComboBox 统计、关键词搜索。
依赖: potato_controls.py (同目录)
"""
import uiautomation as auto
from potato_controls import PotatoWindow, PotatoComboBox


def print_combos(combos):
    """打印 ComboBox 列表摘要"""
    if not combos:
        print("  (无)")
        return
    for i, cb in enumerate(combos[:5]):
        r = cb.rect
        pos = f"({r.left},{r.top})" if r else "(offscreen)"
        print(f"  [{i}] {pos} 可见={cb.is_visible} 值='{cb.value}'")
    if len(combos) > 5:
        print(f"  ... 共 {len(combos)} 个")


def main():
    print("PotatoVN UIA 探测")
    print("=" * 48)

    win = PotatoWindow()
    if not win.find():
        print("错误: 未找到 PotatoVN 窗口")
        return

    print(f"\n窗口: {win.class_name}")
    r = win.rect
    if r:
        print(f"位置: ({r.left},{r.top}) {r.width()}x{r.height()}")

    # ── ComboBox 统计 ──
    print(f"\n── ComboBox 统计 ──")
    all_combos = PotatoComboBox.find_all(win.element)
    visible = PotatoComboBox.filter_visible(all_combos)
    none_combos = PotatoComboBox.find_none(visible)

    print(f"总数: {len(all_combos)}")
    print(f"可见: {len(visible)}")
    print(f"当前 None: {len(none_combos)}")

    value_counts = {}
    for cb in all_combos:
        v = cb.value
        value_counts[v] = value_counts.get(v, 0) + 1
    print(f"值分布: {value_counts}")

    # ── 可见 ComboBox 详情 ──
    print(f"\n── 可见 ComboBox ──")
    print_combos(visible)

    # ── 置为 None 的 ComboBox ──
    print(f"\n── 当前为 'None' 的 ──")
    print_combos(none_combos)

    # ── 控件树（精简版） ──
    print(f"\n── 控件树 (深度 4) ──")

    def print_tree(ctrl, depth=0, max_depth=4):
        if depth > max_depth:
            return
        indent = "  " * depth
        try:
            name = ctrl.Name or ""
            ctype = ctrl.ControlTypeName or "?"
            aid = ctrl.AutomationId or ""
        except Exception:
            print(f"{indent}(无法读取)")
            return

        if name or aid:
            marker = ">>> " if "Combo" in ctype else ""
            print(f"{indent}{marker}[{ctype}] name='{name[:50]}' id='{aid[:30]}'")

        try:
            for child in ctrl.GetChildren():
                print_tree(child, depth + 1, max_depth)
        except Exception:
            pass

    print_tree(win.element)


if __name__ == "__main__":
    main()
