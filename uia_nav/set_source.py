"""
set_source.py — 批量操控 PotatoVN: 搜刮源 None→Mixed + 填入 VNDB/Bangumi ID

用法:
  python set_source.py [zip路径]

  默认 zip: C:\\Users\\29267\\Desktop\\galgamedata\\PotatoVN_FINAL.pvnExport.zip

依赖: potato_controls.py (同目录)
"""
import time
import sys
from potato_controls import (
    PotatoWindow, PotatoComboBox, PotatoIdEditor,
    GameIdMapper, ListScroller, DEFAULT_ZIP_PATH
)


def main():
    zip_path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_ZIP_PATH

    print("PotatoVN 搜刮源 + ID 操控")
    print("=" * 56)

    # ── 步骤 1: 加载 ID 映射 ──
    print(f"[1] 加载 ID 映射: {zip_path}")
    mapper = GameIdMapper(zip_path)
    if mapper.load():
        print(f"    加载 {mapper.count} 条映射")
        # 注入手动搜索的 VNDB ID
        try:
            from vndb_manual_map import MANUAL_VNDB_MAP
            mapper._name_to_ids.update(
                {k: {"vndb": v} for k, v in MANUAL_VNDB_MAP.items()}
            )
            print(f"    注入 {len(MANUAL_VNDB_MAP)} 条手动映射")
        except ImportError:
            pass
    else:
        print("    警告: 无法加载映射，将跳过 ID 填入")

    # ── 步骤 2: 定位窗口 ──
    print("[2] 定位窗口...", end=" ")
    win = PotatoWindow()
    if not win.find():
        print("\n错误: 未找到 PotatoVN 窗口")
        return
    print(f"OK ({win.class_name})")

    win.ensure_visible()
    time.sleep(0.5)

    # ── 步骤 3: 主循环 ──
    print("[3] 开始操作\n")
    scroller = ListScroller(win)
    total_source_changed = 0
    total_id_filled = 0
    total_failed = 0
    MAX_ROUNDS = 60
    MAX_CONSECUTIVE_FAIL = 5

    for rnd in range(1, MAX_ROUNDS + 1):
        win.refresh()
        time.sleep(0.2)

        # 获取当前页数据
        all_combos = PotatoComboBox.find_all(win.element)
        visible_combos = PotatoComboBox.filter_visible(all_combos)
        none_combos = PotatoComboBox.find_none(visible_combos)
        id_editors = PotatoIdEditor.find_visible_games(win.element)

        print(f"  [轮次 {rnd}] ComboBox:{len(visible_combos)} "
              f"None:{len(none_combos)} ID编辑器:{len(id_editors)}")

        # ── A. 填入 ID ──
        filled_this_round = 0
        if mapper.loaded and id_editors:
            for editor in id_editors:
                missing = editor.missing_sources
                if not missing:
                    continue  # 四个源都有值，跳过

                gname = editor.game_name
                ids = mapper.lookup(gname)
                if not ids:
                    continue

                # 只填有值的源
                n = editor.fill_any(ids)
                if n:
                    filled_this_round += n
                    total_id_filled += n

        if filled_this_round:
            print(f"    ID填入: {filled_this_round} 个字段")

        # ── B. 改搜刮源 None → Mixed ──
        consecutive_fail = 0
        if none_combos:
            for i, cb in enumerate(none_combos):
                print(f"    Source [{i+1}/{len(none_combos)}] None→Mixed...", end=" ")
                if cb.set_to("Mixed"):
                    print("OK")
                    total_source_changed += 1
                    consecutive_fail = 0
                else:
                    print("失败")
                    total_failed += 1
                    consecutive_fail += 1
                    if consecutive_fail >= MAX_CONSECUTIVE_FAIL:
                        print(f"\n  !! 连续 {MAX_CONSECUTIVE_FAIL} 次失败，中止。")
                        report(total_source_changed, total_id_filled, total_failed)
                        return
                time.sleep(0.06)

        # ── C. 滚动 ──
        if scroller.exhausted:
            print(f"\n  已连续 {scroller._max_scroll_attempts} 次无效滚动，到达底部。")
            break

        print(f"    滚动...", end=" ")
        ok = scroller.scroll()
        print("OK" if ok else "无效")

        if not ok and scroller.exhausted:
            print(f"\n  到底，退出。")
            break

    report(total_source_changed, total_id_filled, total_failed)


def report(source, id_count, failed):
    print(f"\n{'=' * 56}")
    print(f"完成。搜刮源: {source} | ID填入: {id_count} | 失败: {failed}")
    if failed > 0:
        print("警告: 存在失败项，请检查界面。")
    if source == 0 and id_count == 0:
        print("没有未处理项，可能已经全部完成。")


if __name__ == "__main__":
    main()
