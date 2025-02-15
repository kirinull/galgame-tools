import zipfile, json, os

src = r'C:\Users\29267\Desktop\galgamedata\PotatoVN_FINAL.pvnExport.zip'
bak = r'C:\Users\29267\Desktop\galgamedata\PotatoVN_FINAL.pvnExport.zip.bak-20260603'

# 1. 从备份读取所有内容
zbak = zipfile.ZipFile(bak, 'r')
all_entries = {}
for fname in zbak.namelist():
    all_entries[fname] = zbak.read(fname)
zbak.close()

print(f'备份共 {len(all_entries)} 个文件')

# 2. 修改 data.galgames.json
json_data = json.loads(all_entries['data.galgames.json'])
for g in json_data:
    name = str(g.get('Name', ''))
    ids = g.get('Ids', [])
    if len(ids) > 2:
        if 'KIMIKOI' in name:
            ids[2] = 'bgm:null,vndb:v22137,ymgal:null,steam:null'
            print(f'修改: {name}')
        elif 'onichan' in name.lower():
            ids[2] = 'bgm:null,vndb:v54607,ymgal:null,steam:null'
            print(f'修改: {name}')

all_entries['data.galgames.json'] = json.dumps(json_data, ensure_ascii=False, indent=2).encode('utf-8')

# 3. 写回完整 zip
with zipfile.ZipFile(src, 'w', zipfile.ZIP_DEFLATED) as zout:
    for fname, data in all_entries.items():
        zout.writestr(fname, data)

print(f'写入完成，共 {len(all_entries)} 个文件')

# 4. 验证
print(f'文件大小: {os.path.getsize(src):,} bytes')

z = zipfile.ZipFile(src)
print(f'验证文件数: {len(z.namelist())}')
json_data2 = json.loads(z.read('data.galgames.json'))
for g in json_data2:
    name = str(g.get('Name', ''))
    if 'KIMIKOI' in name or 'onichan' in name.lower():
        ids = g.get('Ids', [])
        print(f'验证: {name} -> {ids[2]}')
z.close()
