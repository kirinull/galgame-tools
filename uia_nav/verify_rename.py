import json

with open('rename_plan.json', 'r', encoding='utf-8') as f:
    plan = json.load(f)
with open('rename_backup.json', 'r', encoding='utf-8') as f:
    backup = json.load(f)

print(f'rename_plan.json: {len(plan)} entries')
print(f'rename_backup.json: {len(backup)} entries')
print()

print('=== First 5 rename entries ===')
for entry in plan[:5]:
    print(f'  current:  {entry["current"][:80]}')
    print(f'  suggest:  {entry["suggested"][:80]}')
    print(f'  vndb: {entry["vndb_id"]}')
    print()
