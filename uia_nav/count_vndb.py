import json
with open('galgame_db.json','r',encoding='utf-8') as f:
    d = json.load(f)
v = [k for k,v in d.items() if v.get('vndb') and k != 'znewgalgame']
print(f'Total entries: {len(d)}')
print(f'With VNDB: {len(v)}')
