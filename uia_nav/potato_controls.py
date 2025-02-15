"""
potato_controls.py — PotatoVN WinUI 3 控件模型

封装 PotatoVN 中关键 UIA 控件的定位与操作。
所有脚本共享此模块，避免重复实现。

核心类型：
  PotatoWindow     — 窗口定位
  PotatoComboBox   — 搜刮源下拉框
  PotatoIdEditor   — ID 文本框
  GameIdMapper     — 从 pvnExport.zip 读取名称→ID 映射
  ListScroller     — ScrollPattern 滚动控制器

依赖: uiautomation
"""
import uiautomation as auto
from uiautomation import ScrollAmount
import time
import zipfile
import json
import re
import os


# ── 窗口 ────────────────────────────────────────────

class PotatoWindow:
    """PotatoVN 主窗口代理"""

    def __init__(self):
        self._window = None

    def find(self, timeout: float = 1.0) -> bool:
        """定位 PotatoVN 窗口，返回是否找到"""
        win = auto.WindowControl(searchDepth=1, Name="PotatoVN")
        if win.Exists(timeout):
            self._window = win
            return True
        # 模糊匹配
        for w in auto.GetRootControl().GetChildren():
            try:
                if "potato" in (w.Name or "").lower():
                    self._window = w
                    return True
            except Exception:
                pass
        return False

    @property
    def element(self):
        return self._window

    @property
    def class_name(self) -> str:
        try:
            return self._window.ClassName
        except Exception:
            return "?"

    @property
    def rect(self):
        try:
            return self._window.BoundingRectangle
        except Exception:
            return None

    def ensure_visible(self):
        """确保窗口在前台（方便观察）"""
        try:
            self._window.SetFocus()
        except Exception:
            pass

    def refresh(self):
        """强制刷新控件树缓存"""
        try:
            self._window.Refind()
        except Exception:
            pass


# ── 搜刮源下拉框 ──────────────────────────────────────

class PotatoComboBox:
    """搜刮源 ComboBox 控件封装"""

    # WinUI 3 全部搜刮源选项
    OPTIONS = ["Bangumi", "Vndb", "Ymgal", "Cngal", "Mixed", "None"]

    def __init__(self, element):
        self._el = element

    @property
    def element(self):
        return self._el

    @property
    def rect(self):
        try:
            return self._el.BoundingRectangle
        except Exception:
            return None

    @property
    def is_visible(self) -> bool:
        """是否在屏幕可见区域内"""
        try:
            r = self.rect
            return r is not None and r.top > 0 and not self._el.IsOffscreen
        except Exception:
            return False

    @property
    def value(self) -> str:
        """当前选中值（通过 SelectionPattern 读取）"""
        try:
            sp = self._el.GetSelectionPattern()
            sel = sp.GetSelection()
            if sel:
                return sel[0].Name or ""
        except Exception:
            pass
        return ""

    def is_none(self) -> bool:
        return self.value == "None"

    def set_to(self, target: str, retries: int = 2) -> bool:
        """
        将 ComboBox 设置为指定值。
        返回是否成功。
        """
        if target not in self.OPTIONS:
            raise ValueError(f"无效选项: {target}，可选: {self.OPTIONS}")

        # 重试循环
        for attempt in range(retries):
            if self._set_to_once(target):
                return True
            if attempt < retries - 1:
                time.sleep(0.3)
                self._el.Refind()
        return False

    def _set_to_once(self, target: str) -> bool:
        """单次设置尝试"""
        try:
            # 1. 读取当前值，已经是目标则跳过
            current = self.value
            if current == target:
                return True

            # 2. 展开
            ecp = self._el.GetExpandCollapsePattern()
            ecp.Expand()
            time.sleep(0.12)

            # 3. 找目标子项
            for child in self._el.GetChildren():
                if (child.Name or "") == target:
                    child.GetSelectionItemPattern().Select()
                    time.sleep(0.08)
                    return True

            # 没找到目标子项
            return False
        except Exception:
            return False

    # ── 静态工厂方法 ──

    @staticmethod
    def find_all(root, max_depth: int = 8) -> list:
        """
        递归搜索控件树中所有 ComboBox（AutomationId='ComboBox'）。
        返回 [PotatoComboBox, ...]
        """
        combos = []

        def _search(ctrl, depth=0):
            if depth > max_depth:
                return
            try:
                if (ctrl.ControlTypeName == "ComboBoxControl"
                        and ctrl.AutomationId == "ComboBox"):
                    combos.append(PotatoComboBox(ctrl))
            except Exception:
                return
            try:
                for child in ctrl.GetChildren():
                    _search(child, depth + 1)
            except Exception:
                pass

        _search(root)
        return combos

    @staticmethod
    def filter_visible(combos: list) -> list:
        """只保留在屏幕可见区域内的 ComboBox"""
        return [c for c in combos if c.is_visible]

    @staticmethod
    def find_none(combos: list) -> list:
        """找到当前值为 None 的 ComboBox"""
        return [c for c in combos if c.is_none()]


# ── ID 映射 ──────────────────────────────────────────

# 默认 zip 路径
DEFAULT_ZIP_PATH = r"C:\Users\29267\Desktop\galgamedata\PotatoVN_FINAL.pvnExport.zip"


class GameIdMapper:
    """从本地数据库或 pvnExport.zip 读取游戏名称 → ID 映射
    
    优先级: galgame_db.json > zip fallback
    """

    def __init__(self, zip_path: str | None = None):
        self._zip_path = zip_path or DEFAULT_ZIP_PATH
        self._db_path = os.path.join(
            os.path.dirname(__file__), "galgame_db.json"
        )
        # name → {"vndb": "v12345", "bgm": "123456"}
        self._name_to_ids: dict[str, dict[str, str]] = {}
        self._loaded = False

    def load(self) -> bool:
        """加载映射表，优先从本地数据库，缺失时回退到 zip"""
        # 优先用本地数据库
        if self._load_from_db():
            self._loaded = True
            return True
        # 回退到 zip
        if self._load_from_zip():
            self._loaded = True
            return True
        return False

    def _load_from_db(self) -> bool:
        """从 galgame_db.json 加载"""
        if not os.path.exists(self._db_path):
            return False
        try:
            with open(self._db_path, encoding="utf-8") as f:
                db = json.load(f)
            for name, entry in db.items():
                if name.startswith("_"):
                    continue
                if not isinstance(entry, dict):
                    continue
                ids = {}
                for k in ["vndb", "bgm", "ymgal", "steam"]:
                    v = entry.get(k)
                    if v:
                        ids[k] = v
                if ids:
                    self._name_to_ids[name] = ids
            return len(self._name_to_ids) > 0
        except Exception:
            return False

    def _load_from_zip(self) -> bool:
        """从 pvnExport.zip 加载（兜底）"""
        if not os.path.exists(self._zip_path):
            return False
        try:
            z = zipfile.ZipFile(self._zip_path)
            data = json.loads(z.read("data.galgames.json"))
            z.close()
            for g in data:
                name = self._extract_name(g)
                if not name:
                    continue
                ids_raw = g.get("Ids", [])
                ids_str = ids_raw[2] if len(ids_raw) > 2 and ids_raw[2] else ""
                ids = self._parse_ids(ids_str)
                if ids:
                    self._name_to_ids[name] = ids
            return len(self._name_to_ids) > 0
        except Exception:
            return False

    def lookup(self, game_name: str) -> dict[str, str] | None:
        """
        用游戏名查 ID。
        匹配策略：精确 → 去英文后缀 → 最长公共前缀 → 包含（选最长的）
        返回 {"vndb": "v12345", "bgm": "123456"} 或 None
        """
        if not self._loaded:
            return None

        # 1. 精确匹配
        if game_name in self._name_to_ids:
            return self._name_to_ids[game_name]

        # 2. 去掉末尾英文/斜杠后缀（"龙姬3／Slobbish" → "龙姬3"）
        clean = re.split(r"[/／]", game_name)[0]
        if clean != game_name and clean in self._name_to_ids:
            return self._name_to_ids[clean]

        # 3. 最长精确包含匹配（避免 "龙姬2" 误匹配到 "龙姬"）
        best_key = None
        best_len = 0
        for key in self._name_to_ids:
            if key in game_name or game_name in key:
                if len(key) > best_len:
                    best_key = key
                    best_len = len(key)
        if best_key:
            return self._name_to_ids[best_key]

        return None

    @property
    def loaded(self) -> bool:
        return self._loaded

    @property
    def count(self) -> int:
        return len(self._name_to_ids)

    @staticmethod
    def _extract_name(entry: dict) -> str:
        """从游戏条目中提取名称"""
        raw = entry.get("Name")
        if isinstance(raw, dict):
            return raw.get("Value", "")
        return str(raw) if raw else ""

    @staticmethod
    def _parse_ids(ids_str: str) -> dict[str, str]:
        """
        解析 "bgm:123,vndb:v456,ymgal:789,steam:null" → {"bgm":"123","vndb":"v456",...}
        """
        result = {}
        for part in ids_str.split(","):
            part = part.strip()
            if ":" in part:
                key, val = part.split(":", 1)
                key = key.strip()
                val = val.strip()
                if val and val != "null":
                    result[key] = val
        return result


# ── ID 文本框 ─────────────────────────────────────────

class PotatoIdEditor:
    """游戏 ID 栏 EditControl 封装。格式: bgm:X,vndb:vY,ymgal:Z,steam:W"""

    ID_RE = re.compile(
        r"bgm:([^,]*),vndb:([^,]*),ymgal:([^,]*),steam:([^,]*)"
    )

    SOURCES = ["bgm", "vndb", "ymgal", "steam"]

    def __init__(self, element, name_editor=None):
        self._el = element
        self._name_editor = name_editor  # 关联的游戏名 EditControl

    @property
    def element(self):
        return self._el

    @property
    def rect(self):
        try:
            return self._el.BoundingRectangle
        except Exception:
            return None

    @property
    def is_visible(self) -> bool:
        try:
            r = self.rect
            return r is not None and r.left > 0 and r.top > 0
        except Exception:
            return False

    @property
    def raw_value(self) -> str:
        """原始 ID 字符串"""
        try:
            return self._el.GetValuePattern().Value or ""
        except Exception:
            return ""

    @property
    def parsed(self) -> dict[str, str]:
        """解析后的 ID 字典"""
        m = self.ID_RE.match(self.raw_value)
        if not m:
            return {}
        return {
            "bgm": m.group(1),
            "vndb": m.group(2),
            "ymgal": m.group(3),
            "steam": m.group(4),
        }

    @property
    def game_name(self) -> str:
        """关联的游戏名称（从同名 EditControl 读取）"""
        if self._name_editor:
            try:
                return self._name_editor.GetValuePattern().Value or ""
            except Exception:
                pass
        return ""

    def is_missing(self, source: str = "vndb") -> bool:
        """检查指定数据源 ID 是否缺失（null 或空）"""
        p = self.parsed
        val = p.get(source, "")
        return val in ("", "null")

    @property
    def missing_sources(self) -> list[str]:
        """返回所有缺失的数据源列表，如 ['vndb', 'bgm']"""
        return [s for s in self.SOURCES if self.is_missing(s)]

    @property
    def filled_sources(self) -> list[str]:
        """返回所有已填入的数据源列表"""
        return [s for s in self.SOURCES if not self.is_missing(s)]

    def fill_any(self, ids: dict[str, str]) -> int:
        """
        从映射中填入任意缺失的数据源，填满为止。
        ids: {"vndb": "v12345", "bgm": "67890", ...}
        返回实际填入的字段数。
        """
        filled = 0
        for source in self.SOURCES:
            if not self.is_missing(source):
                continue
            value = ids.get(source, "")
            if not value:
                continue
            if self.fill(source, value):
                filled += 1
        return filled

    def fill(self, source: str, value: str) -> bool:
        """
        填入指定数据源的 ID。
        例: editor.fill("vndb", "v34121")
        """
        if not self.is_missing(source):
            return True  # 已有值，不需要填

        raw = self.raw_value
        if not raw:
            return False

        # 替换: vndb:null → vndb:v34121
        pattern = f"{source}:null"
        if pattern in raw:
            new_val = raw.replace(pattern, f"{source}:{value}")
        elif f"{source}:" in raw:
            # 空值: vndb: → vndb:v34121
            new_val = raw.replace(f"{source}:", f"{source}:{value}")
        else:
            return False

        try:
            self._el.GetValuePattern().SetValue(new_val)
            return True
        except Exception:
            return False

    # ── 静态工厂方法 ──

    @staticmethod
    def find_visible_games(root) -> list:
        """
        找到当前页所有可见的游戏条目。
        返回 [(PotatoIdEditor, game_name), ...] 的配对列表。
        每个配对包含游戏名 EditControl 和 ID EditControl。
        """
        # 收集所有可见的 EditControl
        all_edits = []

        def _collect(ctrl, depth=0):
            if depth > 6:
                return
            try:
                if ctrl.ControlTypeName == "EditControl":
                    try:
                        r = ctrl.BoundingRectangle
                        if r and r.left > 0 and r.top > 0:
                            all_edits.append(ctrl)
                    except Exception:
                        pass
            except Exception:
                return
            try:
                for c in ctrl.GetChildren():
                    _collect(c, depth + 1)
            except Exception:
                pass

        _collect(root)

        # 按 Y 坐标排序
        all_edits.sort(key=lambda e: e.BoundingRectangle.top if e.BoundingRectangle else 0)

        # 配对：ID EditControl 的 rect 通常比游戏名 EditControl 靠右
        # 游戏名 EditControl 的值通常是 [Developer]GameName 格式
        # ID EditControl 的值是 bgm:,vndb:null,... 格式
        games = []
        i = 0
        while i < len(all_edits) - 1:
            try:
                v1 = all_edits[i].GetValuePattern().Value or ""
                v2 = all_edits[i + 1].GetValuePattern().Value or ""
            except Exception:
                i += 1
                continue

            # v1 是游戏名（不以 bgm: 开头），v2 是 ID
            if not v1.startswith("bgm:") and v2.startswith("bgm:"):
                editor = PotatoIdEditor(all_edits[i + 1], all_edits[i])
                games.append(editor)
                i += 2
            else:
                i += 1

        return games


# ── 滚动 ────────────────────────────────────────────

class ListScroller:
    """
    游戏列表滚动控制。
    使用 WinUI 3 ListView 的 ScrollPattern 进行精确翻页，
    并用 VerticalScrollPercent 验证滚动效果。
    """

    def __init__(self, window: PotatoWindow):
        self._window = window
        self._scroll_attempts = 0
        self._max_scroll_attempts = 5
        self._last_scroll_pct = None

    @property
    def exhausted(self) -> bool:
        return self._scroll_attempts >= self._max_scroll_attempts

    def reset(self):
        self._scroll_attempts = 0

    def _find_listview(self):
        """定位 ListView 控件（含有 ScrollPattern 的 ListControl）"""
        result = [None]

        def _search(ctrl, depth=0):
            if depth > 6 or result[0]:
                return
            try:
                if ctrl.ControlTypeName == "ListControl":
                    try:
                        ctrl.GetScrollPattern()
                        result[0] = ctrl
                        return
                    except Exception:
                        pass
            except Exception:
                return
            try:
                for c in ctrl.GetChildren():
                    _search(c, depth + 1)
            except Exception:
                pass

        _search(self._window.element)
        return result[0]

    def _get_scroll_pct(self) -> float | None:
        """获取当前 VerticalScrollPercent"""
        lv = self._find_listview()
        if not lv:
            return None
        try:
            return lv.GetScrollPattern().VerticalScrollPercent
        except Exception:
            return None

    def scroll(self) -> bool:
        """
        向下翻一页（LargeIncrement）。
        用 VerticalScrollPercent 验证是否确实滚动了。
        返回 True 表示发生了滚动。
        """
        before = self._get_scroll_pct()
        if before is None:
            # 备用：鼠标滚轮
            try:
                self._window.element.WheelDown(10)
            except Exception:
                pass
            time.sleep(0.5)
            self._window.refresh()
            self.reset()
            return True

        # 用 ScrollPattern 翻页
        try:
            lv = self._find_listview()
            if lv:
                lv.GetScrollPattern().Scroll(
                    ScrollAmount.NoAmount, ScrollAmount.LargeIncrement
                )
        except Exception:
            pass

        time.sleep(0.5)
        self._window.refresh()

        after = self._get_scroll_pct()

        if after is not None and after != before:
            self._last_scroll_pct = after
            self.reset()
            return True
        else:
            self._scroll_attempts += 1
            return False
