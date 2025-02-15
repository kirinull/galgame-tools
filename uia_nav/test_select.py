"""
test_select.py — 单步验证：读取并操作一个 ComboBox

用法:
  python test_select.py

用途: 验证 potato_controls.PotatoComboBox 的读写能力。
      每次只操作第一个可见 ComboBox，读完当前值后改成 Mixed。

依赖: potato_controls.py (同目录)
"""
from potato_controls import PotatoWindow, PotatoComboBox


def main():
    print("PotatoVN ComboBox 单步验证")
    print("=" * 40)

    win = PotatoWindow()
    if not win.find():
        print("错误: 未找到 PotatoVN 窗口")
        return

    print(f"窗口: {win.class_name}")

    all_combos = PotatoComboBox.find_all(win.element)
    visible = PotatoComboBox.filter_visible(all_combos)

    print(f"\n共 {len(all_combos)} 个 ComboBox，{len(visible)} 个可见\n")

    if not visible:
        print("无可见 ComboBox")
        return

    # 操作第一个
    cb = visible[0]
    r = cb.rect
    print(f"目标: ({r.left},{r.top}) {r.width()}x{r.height()}")
    print(f"当前值: '{cb.value}'")

    if cb.value == "Mixed":
        print("已经是 Mixed，跳过。")
        return

    print("执行: set_to('Mixed')...")
    ok = cb.set_to("Mixed")
    if ok:
        print(f"结果: 成功，当前值 = '{cb.value}'")
    else:
        print(f"结果: 失败，当前值 = '{cb.value}'")


if __name__ == "__main__":
    main()
