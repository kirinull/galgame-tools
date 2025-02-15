#!/usr/bin/env python3
"""
PotatoVN 游戏 VNDB ID 批量查找脚本
对 JSON 中缺少 vndb 的游戏，用多种策略爬取 VNDB API。
每 50 个写入一次进度，支持中途中断续跑。
"""

import json
import re
import time
import urllib.request
import urllib.error
import sys
import os
import ssl

# ── 配置 ──
JSON_PATH = r"C:\Users\29267\Desktop\galgamedata\PotatoVN_26-05-29.pvexport\data.galgames.json"
BACKUP_PATH = JSON_PATH + ".pre_vndb_search.bak"
API_URL = "https://api.vndb.org/kana/vn"
REQUEST_DELAY = 0.35
REQUEST_TIMEOUT = 12
BATCH_SAVE = 50
USER_AGENT = "PotatoVN-IDSync/1.0"

# 正则
RE_COMPANY_PREFIX = re.compile(r'^\[([^\]]+)\]\s*')
RE_VERSION = re.compile(r'\s*(?:Ver|v|V|version|Version)\s*\d+[\.\d]*\s*$', re.IGNORECASE)
RE_CHINESE = re.compile(r'[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]')
RE_BRACKET_CONTENT = re.compile(r'[\[\]【】（）()《》〈〉「」『』][^\[\]【】（）()《》〈〉「」『』]*[\[\]【】（）()《》〈〉「」『』]')
RE_AI_SUFFIX = re.compile(r'_(?:ai|claude|gemini|gpt)[-_]?.*$', re.IGNORECASE)
RE_CHS_TAG = re.compile(r'(?:【[^】]*汉化[^】]*】|【[^】]*中文[^】]*】|【[^】]*官中[^】]*】)', re.IGNORECASE)
RE_VERSION_TAIL = re.compile(r'\s*(?:Ver|v|V)\s*[\d][\d.]*(?:\s*版)?\s*$', re.IGNORECASE)
RE_PATCH_TAG = re.compile(r'(?:GPT汉化|机翻|汉化补丁|汉化组|汉化版|硬盘版|无修正|无码|完整版|完备版|官方中文|中文版|汉化)', re.IGNORECASE)
RE_MULTI_SPACE = re.compile(r'\s+')
RE_PUNCT = re.compile(r'[．・：★☆◆◇♪♫♬〜～＿\-_]+')
RE_SPECIAL_BRACKET = re.compile(r'[【】「」『』《》〈〉〔〕〖〗]')
RE_FOLDER_NAME = re.compile(r'^(?:\[[^\]]*\]|【[^】]*】)?\s*(.+?)(?:\s+(?:Ver|v|V)\s*[\d.]+)?$')


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def vndb_search(title, retries=2):
    """查询 VNDB，返回 (vndb_id, developer_name) 或 (None, None)"""
    if not title or len(title) < 2:
        return None, None

    search_title = RE_MULTI_SPACE.sub(' ', title).strip()
    if not search_title or len(search_title) < 2:
        return None, None

    for attempt in range(retries):
        try:
            payload = json.dumps({
                "filters": ["search", "=", search_title],
                "fields": "id,title,developers.name",
                "results": 1
            }).encode('utf-8')

            req = urllib.request.Request(
                API_URL, data=payload,
                headers={
                    'Content-Type': 'application/json',
                    'User-Agent': USER_AGENT,
                }
            )
            ctx = ssl.create_default_context()
            with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT, context=ctx) as resp:
                result = json.loads(resp.read().decode('utf-8'))

            results = result.get('results', [])
            if results:
                vn = results[0]
                vid = vn.get('id', '')       # e.g. "v13260"
                devs = vn.get('developers', [])
                dev_name = devs[0]['name'] if devs else ''
                return vid, dev_name

            return None, None

        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None, None
            log(f"  HTTP {e.code} retry {attempt+1}")
            if attempt < retries - 1:
                time.sleep(2)
        except urllib.error.URLError as e:
            log(f"  Network error: {e.reason} retry {attempt+1}")
            if attempt < retries - 1:
                time.sleep(3)
        except json.JSONDecodeError:
            log(f"  JSON decode error retry {attempt+1}")
            if attempt < retries - 1:
                time.sleep(2)
        except Exception as e:
            log(f"  Unexpected error: {e}")
            if attempt < retries - 1:
                time.sleep(2)

    return None, None


def strip_company(name):
    """去掉 [Company] 前缀"""
    return RE_COMPANY_PREFIX.sub('', name).strip()

def extract_company(name):
    """提取公司名"""
    m = RE_COMPANY_PREFIX.match(name)
    return m.group(1) if m else ''

def clean_game_name(name):
    """综合清理游戏名"""
    s = name
    # 去掉各种中文标签
    s = RE_CHS_TAG.sub(' ', s)
    # 去掉 AI 后缀
    s = RE_AI_SUFFIX.sub('', s)
    # 去掉补丁标记
    s = RE_PATCH_TAG.sub('', s)
    # 去掉版本号
    s = RE_VERSION_TAIL.sub('', s)
    s = RE_VERSION.sub('', s)
    # 去掉特殊括号
    s = RE_SPECIAL_BRACKET.sub(' ', s)
    # 去掉括号内容如 (假) 【官中】等，保留括号本身变成空格
    s = RE_BRACKET_CONTENT.sub(' ', s)
    # 去掉多余标点
    s = RE_PUNCT.sub(' ', s)
    s = RE_MULTI_SPACE.sub(' ', s).strip()
    return s


def generate_search_terms(name_val, orig_val, dev_val):
    """
    为单个游戏生成一组搜索词。
    返回 [(term, description), ...]
    """
    terms = []
    added = set()

    def add(term, desc):
        t = RE_MULTI_SPACE.sub(' ', term).strip()
        if t and len(t) >= 2 and t.lower() not in added:
            added.add(t.lower())
            terms.append((t, desc))

    # ── 0: 原始名称（如果有）──
    if orig_val and orig_val not in ('None', 'none', ''):
        add(orig_val, "0.OriginalName")

        # 清理原始名称
        cleaned_orig = clean_game_name(orig_val)
        if cleaned_orig != orig_val:
            add(cleaned_orig, "0a.Orig-cleaned")

    # ── 1: Name 原始值 ──
    n = name_val
    add(n, "1.RawName")

    # ── 2: 去掉 [Company] ──
    no_comp = strip_company(n)
    if no_comp != n:
        add(no_comp, "2.NoCompany")

    # ── 3: 去掉版本号 ──
    no_ver = RE_VERSION.sub('', no_comp)
    if no_ver != no_comp:
        add(no_ver, "3.NoVersion")

    # ── 4: 全面清理 ──
    cleaned = clean_game_name(n)
    if cleaned != n:
        add(cleaned, "4.Cleaned")

    # ── 5: 如果 Name 里有中文，去掉中文只留英文/日文 ──
    if RE_CHINESE.search(n):
        en_only = clean_game_name(n)
        en_only = RE_CHINESE.sub(' ', en_only)
        en_only = RE_MULTI_SPACE.sub(' ', en_only).strip()
        # 尝试取英文部分（日文假名也可能被保留）
        if en_only and len(en_only) >= 3 and en_only.lower() not in added:
            add(en_only, "5.NoChinese")

        # 也试取英文中看起来像标题的部分（去掉太短或常见词）
        words = [w for w in en_only.split() if len(w) > 1 and w.lower() not in ('the','a','an','of','in','on','at','to','for','with','and','or','is','are','fd','vol')]
        if words:
            en_title = ' '.join(words)
            if en_title and len(en_title) >= 3:
                add(en_title, "5a.EngWords")

    # ── 6: 用开发者补充搜索 ──
    if dev_val and dev_val not in ('——', '--', '', 'None', 'none', None, '默认机构'):
        # 用公司名+关键词
        no_comp_base = clean_game_name(no_comp)
        first_word = no_comp_base.split()[0] if no_comp_base.split() else ''
        if first_word and len(first_word) >= 2:
            add(f"{dev_val} {first_word}", "6.Dev+FirstWord")

        # 也用开发者搜原始名称
        if orig_val and orig_val not in ('None', 'none', ''):
            cleaned_orig = clean_game_name(orig_val)
            if cleaned_orig:
                add(f"{dev_val} {cleaned_orig}", "6a.Dev+Orig")

    # ── 7: 从文件名/路径提取 ──
    # Name 往往像 "[Company]GameName_v1.0" 或 "SomeFileLikeThis"
    # 尝试取不带路径的最后一个部分
    if '/' in n or '\\' in n:
        basename = n.replace('\\', '/').split('/')[-1]
        if basename and basename != n:
            add(basename, "7.Basename")

    # ── 8: 取名字前几个词 ──
    words = no_comp.split()
    for i in range(min(len(words), 4), 1, -1):
        partial = ' '.join(words[:i])
        partial_clean = RE_VERSION.sub('', partial).strip()
        if partial_clean:
            add(partial_clean, f"8.Partial-{i}w")

    # ── 9: 用原始名最后一截（可能是日文罗马音标题）──
    if orig_val and orig_val not in ('None', 'none', ''):
        orig_cleaned = clean_game_name(orig_val)
        orig_words = orig_cleaned.split()
        if len(orig_words) > 1:
            for i in range(min(len(orig_words), 3), 1, -1):
                partial_orig = ' '.join(orig_words[-i:])
                add(partial_orig, f"9.OrigTail-{i}")

    # ── 10: 尝试只留英文/罗马音 ──
    # 去掉所有 CJK 和特殊符号
    en_romaji_only = re.sub(r'[^\x20-\x7Ea-zA-Z\s]', ' ', clean_game_name(n))
    en_romaji_only = RE_MULTI_SPACE.sub(' ', en_romaji_only).strip()
    if en_romaji_only and len(en_romaji_only) >= 3:
        add(en_romaji_only, "10.RomajiOnly")

    return terms


def make_ids_string(vndb_id, old_ids):
    """
    构造新的 Ids[2] 字符串。
    vndb_id 格式如 "v13260"（来自 VNDB API 返回值）
    """
    new_vndb_entry = f"vndb:{vndb_id}"

    if old_ids and isinstance(old_ids, str) and old_ids.strip() not in ('', 'None', 'null'):
        parts = old_ids.split(',')
        has_vndb = False
        new_parts = []
        for p in parts:
            stripped = p.strip()
            if stripped.startswith('vndb:'):
                new_parts.append(new_vndb_entry)
                has_vndb = True
            else:
                new_parts.append(stripped)
        if not has_vndb:
            # 在 bgm 之后插入
            for i, p in enumerate(new_parts):
                if p.startswith('bgm:'):
                    new_parts.insert(i + 1, new_vndb_entry)
                    break
            else:
                new_parts.append(new_vndb_entry)
        return ','.join(new_parts)
    else:
        return f"bgm:null,{new_vndb_entry},ymgal:null,steam:null"


def has_vndb_id(game):
    """检查游戏是否已有 vndb ID"""
    ids = game.get('Ids', [])
    if isinstance(ids, list) and len(ids) > 2:
        raw = ids[2]
        if raw and isinstance(raw, str):
            for part in raw.split(','):
                p = part.strip()
                if p.startswith('vndb:') and p != 'vndb:null' and p != 'vndb:' and p != 'vndb':
                    return True
    return False


# ── 主流程 ──
def main():
    log("正在读取 JSON ...")
    with open(JSON_PATH, 'r', encoding='utf-8') as f:
        games = json.load(f)

    if not isinstance(games, list):
        log("错误：JSON 根节点不是数组")
        sys.exit(1)

    total = len(games)
    log(f"共 {total} 个游戏")

    # 创建备份
    if not os.path.exists(BACKUP_PATH):
        with open(BACKUP_PATH, 'w', encoding='utf-8') as f:
            json.dump(games, f, ensure_ascii=False, indent=2)
        log(f"已备份到 {BACKUP_PATH}")

    # 找出需要查的游戏
    pending = []
    for idx, game in enumerate(games):
        if not has_vndb_id(game):
            pending.append(idx)

    log(f"待查找 VNDB ID: {len(pending)} 个")
    log(f"已有 VNDB ID: {total - len(pending)} 个")

    if not pending:
        log("没有需要查找的游戏，退出。")
        return

    # ── 批量查找 ──
    found_count = 0
    total_attempts = 0

    for batch_start in range(0, len(pending), BATCH_SAVE):
        batch = pending[batch_start:batch_start + BATCH_SAVE]

        for idx_pos, game_idx in enumerate(batch):
            game = games[game_idx]
            name_val = game.get('Name', {}).get('Value', '')
            orig_val = game.get('OriginalName', {}).get('Value', '')
            dev_val = game.get('Developer', {}).get('Value', '')

            search_terms = generate_search_terms(name_val, orig_val, dev_val)
            found = None

            log(f"\n[{game_idx}/{total}] {name_val}")
            if orig_val and orig_val not in ('None', 'none', ''):
                log(f"  原名: {orig_val}")

            for term, desc in search_terms:
                total_attempts += 1
                log(f"  → [{desc}] '{term[:60]}'")
                vid, dev_name = vndb_search(term)

                if vid:
                    log(f"  ✓ FOUND: vndb:{vid}  dev:{dev_name}")
                    found = (vid, dev_name)
                    break
                else:
                    log(f"  ✗ no match")

                time.sleep(REQUEST_DELAY)

            if found:
                vid, dev_name = found
                old_ids = game.get('Ids', [None] * 8)
                if len(old_ids) < 8:
                    old_ids = old_ids + [None] * (8 - len(old_ids))
                old_ids[2] = make_ids_string(vid, old_ids[2] if len(old_ids) > 2 else None)
                game['Ids'] = old_ids

                # 更新 Developer（如果是默认值）
                curr_dev = game.get('Developer', {}).get('Value', '')
                if dev_name and curr_dev in ('——', '--', '', None, 'None', '默认机构'):
                    if 'Developer' not in game or not isinstance(game['Developer'], dict):
                        game['Developer'] = {}
                    game['Developer'] = {"Value": dev_name, "IsLock": False}
                    log(f"  ℹ 更新 Developer → {dev_name}")

                found_count += 1
            else:
                log(f"  ✗ ALL STRATEGIES EXHAUSTED")

            batch_processed = idx_pos + 1
            log(f"  [{batch_processed}/{len(batch)} in batch | total found: {found_count}]")

        # 每批保存
        processed = min(batch_start + BATCH_SAVE, len(pending))
        log(f"\n{'='*50}")
        log(f"保存进度: 已找到 {found_count} / 已处理 {processed}")
        log(f"{'='*50}")
        with open(JSON_PATH, 'w', encoding='utf-8') as f:
            json.dump(games, f, ensure_ascii=False, indent=2)
        log(f"已保存到 {JSON_PATH}")

    # 最终保存
    with open(JSON_PATH, 'w', encoding='utf-8') as f:
        json.dump(games, f, ensure_ascii=False, indent=2)

    log(f"\n{'='*50}")
    log(f"完成！")
    log(f"API 调用: {total_attempts} 次")
    log(f"找到: {found_count}")
    log(f"失败: {len(pending) - found_count}")
    log(f"{'='*50}")


if __name__ == '__main__':
    main()
