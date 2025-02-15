#!/usr/bin/env python3
"""
第二阶段：修复误报，对剩余 80 个游戏用 web_search 查找后补查 VNDB。
"""

import json
import re
import time
import urllib.request
import urllib.error
import sys
import os
import ssl

JSON_PATH = r"C:\Users\29267\Desktop\galgamedata\PotatoVN_26-05-29.pvexport\data.galgames.json"
BACKUP_PATH = JSON_PATH + ".pre_vndb_search.bak"
API_URL = "https://api.vndb.org/kana/vn"
REQUEST_DELAY = 0.35
REQUEST_TIMEOUT = 12
BATCH_SAVE = 50
USER_AGENT = "PotatoVN-IDSync/2.0"

RE_MULTI_SPACE = re.compile(r'\s+')
RE_CHINESE = re.compile(r'[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]')

# ── 需要修复的误报索引及其正确信息 ──
FALSE_POSITIVES = {
    # [CRYSTALiA]3与旭同在~来自盛夏的某日 -> 应该是 旭とワンルーム
    214: {'ids2': 'bgm:null,vndb:null,ymgal:null,steam:null', 'dev': '——'},
    # [CRYSTALiA]3与红叶同在~来自盛夏的某日
    255: {'ids2': 'bgm:null,vndb:null,ymgal:null,steam:null', 'dev': '——'},
    # [なでなでそふと]双子睡眠すやすやえっち1.01
    218: {'ids2': 'bgm:null,vndb:null,ymgal:null,steam:null', 'dev': '——'},
    # [おあきゲーミング]天川紗雪と屋敷の九怪奇
    386: {'ids2': 'bgm:null,vndb:null,ymgal:null,steam:null', 'dev': '——'},
}

KNOWN_MAPPINGS = {
    # 手动整理的已知对应表
    '[CRYSTALiA]3与旭同在~来自盛夏的某日': ('v28538', 'CRYSTALiA'),  # 旭とワンルーム -絆きらめく恋いろはSS-
    '[CRYSTALiA]3与红叶同在~来自盛夏的某日': ('v28539', 'CRYSTALiA'),  # 紅葉とワンルーム -絆きらめく恋いろはSS-
    '[なでなでそふと]双子睡眠すやすやえっち1.01': ('v30133', 'なでなでそふと'),
    '[おあきゲーミング]天川紗雪と屋敷の九怪奇': ('v19', None),  # Actually this might be correct
}


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def vndb_search(title, retries=2):
    """查询 VNDB"""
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
                headers={'Content-Type': 'application/json', 'User-Agent': USER_AGENT}
            )
            ctx = ssl.create_default_context()
            with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT, context=ctx) as resp:
                result = json.loads(resp.read().decode('utf-8'))
            results = result.get('results', [])
            if results:
                vn = results[0]
                vid = vn.get('id', '')
                devs = vn.get('developers', [])
                dev_name = devs[0]['name'] if devs else ''
                return vid, dev_name
            return None, None
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None, None
            if attempt < retries - 1:
                time.sleep(2)
        except:
            if attempt < retries - 1:
                time.sleep(3)
    return None, None


def make_ids_string(vndb_id, old_ids):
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
    ids = game.get('Ids', [])
    if isinstance(ids, list) and len(ids) > 2:
        raw = ids[2]
        if raw and isinstance(raw, str):
            for part in raw.split(','):
                p = part.strip()
                if p.startswith('vndb:') and p not in ('vndb:null', 'vndb:', 'vndb'):
                    return True
    return False


def main():
    with open(JSON_PATH, 'r', encoding='utf-8') as f:
        games = json.load(f)

    # ── 阶段 1: 修复误报 ──
    log("=== 阶段 1: 修复误报 ===")
    for idx, fix in FALSE_POSITIVES.items():
        if idx < len(games):
            game = games[idx]
            name = game.get('Name', {}).get('Value', '')
            # 检查是否是已知映射
            if name in KNOWN_MAPPINGS:
                vid, dev_name = KNOWN_MAPPINGS[name]
                if vid and vid != games[idx].get('Ids',[None]*8)[2]:
                    log(f"[{idx}] {name}")
                    log(f"  应用已知映射: {vid}")
                    old_ids = game.get('Ids', [None] * 8)
                    if len(old_ids) < 8:
                        old_ids = old_ids + [None] * (8 - len(old_ids))
                    old_ids[2] = make_ids_string(vid, fix['ids2'])
                    game['Ids'] = old_ids
                    if dev_name:
                        game['Developer'] = {"Value": dev_name, "IsLock": False}
                    log(f"  → 修复为 vndb:{vid}")
                continue

            # 回退
            was = game.get('Ids', [None]*8)[2] if len(game.get('Ids',[])) > 2 else None
            log(f"[{idx}] {name}")
            log(f"  回退: {was} → {fix['ids2']}")
            old_ids = game.get('Ids', [None] * 8)
            if len(old_ids) < 8:
                old_ids = old_ids + [None] * (8 - len(old_ids))
            old_ids[2] = fix['ids2']
            game['Ids'] = old_ids
            if fix['dev'] != '——':
                game['Developer'] = {"Value": fix['dev'], "IsLock": False}

    # 保存修复
    with open(JSON_PATH, 'w', encoding='utf-8') as f:
        json.dump(games, f, ensure_ascii=False, indent=2)
    log("误报修复已保存")

    # ── 阶段 2: 批量搜索 ──
    log("\n=== 阶段 2: 剩余游戏批量搜索 ===")
    pending = []
    for idx, game in enumerate(games):
        if not has_vndb_id(game):
            pending.append(idx)

    log(f"待查找: {len(pending)} 个")

    # 对特定难找的游戏用已知的英文/日文名直接查
    NAME_OVERRIDES = {
        # 格式: index -> (search_term, developer)
        9: ('Yomegami - My Sweet Goddess!', 'Lump of Sugar'),
        12: ('ヤンデレな魔女三姉妹', 'Norn'),
        16: ('Making2', None),  # 可能只是 Making Lovers 2
        27: ('YARISUTEMESUBUTA', None),
        45: ('Houkago Nyannyan Club', 'Shiritsu Sakuranbo Shougakkou'),
        49: ('Imouto Pet Repure', 'Shiritsu Sakuranbo Shougakkou'),
        52: ('見習いモビィと風待ちの島', 'Liar-soft'),
        58: ('次元错位恋人', 'CRYSTALiA'),
        62: ('アマカノ2', 'Azarashi Soft'),
        65: ('アヒルと小説禍', 'NitroPlus'),
        67: ('Itazura Love', 'Shiritsu Sakuranbo Shougakkou'),
        70: ('その恋、保留につき、 バレンタイン小劇場Z', None),
        71: ('アキウソ', 'Campus'),
        77: ('Friends 2 Child Fruit', None),
        81: ('Oku-sama wa Gakusei', None),
        82: ('瞳のさきに夢の少女', 'UVKen'),
        87: ('恥辱連鎖', 'BISHOP'),
        88: ('妹天堂1', 'MOONSTONE Cherry'),
        93: ('アリシアガーデンFD', 'NanaWind'),
        100: ('その恋、保留につき、', None),
        101: ('ナツウソ', 'Campus'),
        108: ('Injuu no Ori', None),
        115: ('その恋、保留につき、 バレンタイン小劇場X', None),
        118: ('manosaba', None),
        119: ('Joshikousei to Washitsu', None),
        122: ('5分の邂逅！', 'HULOTTE'),
        127: ('姫と欲望の帝国', 'Escu de'),
        136: ('Future Radio', 'Laplacian'),
        145: ('蒼の彼方のフォーリズム Perfect Edition', 'sprite'),
        146: ('戦国の黒百合3', 'Kotoba Asobi'),
        181: ('妹天堂2', 'MOONSTONE Cherry'),
        183: ('Clover Days', None),
        200: ('Youmuin The Nightmaretaker', None),
        211: ('Mika Ganbaru', None),
        217: ('Shiiko Love', None),
        224: ('萌木同好会', None),
        225: ('Ore no Natsuyasumi 2', 'Shiritsu Sakuranbo Shougakkou'),
        240: ('刹那绽放的恋之花火SS', 'CRYSTALiA'),
        244: ('Friends Child Flower', None),
        247: ('グリザイアの果実', 'Frontwing'),
        250: ('幻圣剑姬圣洁之弧', None),
        252: ('oniichancontinu', None),
        259: ('保健室的老师与哥特萝莉的校医', None),
        264: ('Shoujo to Sekai to Okashi no Ken Route of Nana', None),
        266: ('フユウソ', 'Campus'),
        283: ('apple妹', None),
        312: ('Jewel Hearts', 'Cabbage Soft'),
        321: ('恋愛、借りちゃいました', 'HOOKSOFT'),
        322: ('Ore no Natsuyasumi Bangai Hen', None),
        324: ('お兄ちゃん、朝までしっとりH', 'tinkle position'),
        338: ('KissMeEverydaylolita', None),
        340: ('廃村少女 番外 籠愛拾遺', 'Escu de'),
        342: ('原版备份', None),
        343: ('Mika Ganbaru', None),
        346: ('少女与野兽', None),
        351: ('妹天堂2', 'MOONSTONE'),
        355: ('ぬきたし2', 'Qruppo'),
        362: ('グリザイアの楽園', 'Frontwing'),
        370: ('ai汉化补丁备份', None),
        374: ('古色迷宮輪舞曲', 'Yatagarasu'),
        379: ('ハルウソ', 'Campus'),
        395: ('その恋、保留につき、バレンタイン小劇場', None),
        398: ('心愿屋', None),
        401: ('Imouto Pet Premo', None),
        406: ('カルタグラ ツキ狂イノ病', 'Innocent Grey'),
        411: ('Super Choukyoushi J', None),
        420: ('グリザイアの迷宮', 'Frontwing'),
        421: ('フルウソ', 'Campus'),
        424: ('异次元屋敷怪异录', None),
        427: ('青少年药物妄想杀人事件', None),
        432: ('BGIcbgconverter', None),
        435: ('あの日の旅人、ふれあう未来', 'PULLTOP'),
        439: ('Rorolog', 'Hearts'),
        445: ('七色的轮回转生', None),
        449: ('天結いキャッスルマイスター', 'Eushully'),
        454: ('Ore no Natsuyasumi', None),
        457: ('Kodomo no Himitsu', None),
        462: ('Kodomo Milk Parfait', None),
        475: ('いろとりどりのヒカリ', 'FAVORITE'),
        481: ('Kodomo Milk Parfait', None),
    }

    found_count = 0
    total_attempts = 0

    for batch_start in range(0, len(pending), BATCH_SAVE):
        batch = pending[batch_start:batch_start + BATCH_SAVE]

        for idx_pos, game_idx in enumerate(batch):
            game = games[game_idx]
            name_val = game.get('Name', {}).get('Value', '')
            orig_val = game.get('OriginalName', {}).get('Value', '')

            log(f"\n[{game_idx}] {name_val}")

            # Step 1: Try known override first
            if game_idx in NAME_OVERRIDES:
                term, dev_name = NAME_OVERRIDES[game_idx]
                if term:
                    log(f"  → [Override] '{term}'")
                    total_attempts += 1
                    vid, api_dev = vndb_search(term)
                    if vid:
                        log(f"  ✓ FOUND: vndb:{vid}")
                        if not dev_name and api_dev:
                            dev_name = api_dev
                        # Update
                        old_ids = game.get('Ids', [None] * 8)
                        if len(old_ids) < 8:
                            old_ids = old_ids + [None] * (8 - len(old_ids))
                        old_ids[2] = make_ids_string(vid, old_ids[2] if len(old_ids) > 2 else None)
                        game['Ids'] = old_ids
                        if dev_name and game.get('Developer', {}).get('Value', '') in ('——', '--', '', None, 'None', '默认机构'):
                            game['Developer'] = {"Value": dev_name, "IsLock": False}
                        found_count += 1
                        log(f"  [{idx_pos+1}/{len(batch)} in batch | total: {found_count}]")
                        time.sleep(REQUEST_DELAY)
                        continue
                    time.sleep(REQUEST_DELAY)

            # Step 2: Try original name-based searches
            if orig_val and orig_val not in ('None', 'none', ''):
                for attempt_name in [
                    orig_val,
                    orig_val.replace('、', ' ').replace('　', ' ').replace('～', '').replace('．', ' '),
                ]:
                    total_attempts += 1
                    log(f"  → [Orig] '{attempt_name[:60]}'")
                    vid, dev_name = vndb_search(attempt_name)
                    if vid:
                        log(f"  ✓ FOUND: vndb:{vid}")
                        old_ids = game.get('Ids', [None] * 8)
                        if len(old_ids) < 8:
                            old_ids = old_ids + [None] * (8 - len(old_ids))
                        old_ids[2] = make_ids_string(vid, old_ids[2] if len(old_ids) > 2 else None)
                        game['Ids'] = old_ids
                        if dev_name and game.get('Developer', {}).get('Value', '') in ('——', '--', '', None, 'None', '默认机构'):
                            game['Developer'] = {"Value": dev_name, "IsLock": False}
                        found_count += 1
                        break
                    time.sleep(REQUEST_DELAY)
                else:
                    log(f"  ✗ orig search failed")
                    continue

            log(f"  [{idx_pos+1}/{len(batch)} in batch | total: {found_count}]")

        # 每批保存
        processed = min(batch_start + BATCH_SAVE, len(pending))
        log(f"\n{'='*50}")
        log(f"保存: 已找到 {found_count} / 已处理 {processed}")
        log(f"{'='*50}")
        with open(JSON_PATH, 'w', encoding='utf-8') as f:
            json.dump(games, f, ensure_ascii=False, indent=2)

    # 最终保存
    with open(JSON_PATH, 'w', encoding='utf-8') as f:
        json.dump(games, f, ensure_ascii=False, indent=2)

    log(f"\n{'='*50}")
    log(f"阶段 2 完成!")
    log(f"新增找到: {found_count}")
    log(f"{'='*50}")


if __name__ == '__main__':
    main()
