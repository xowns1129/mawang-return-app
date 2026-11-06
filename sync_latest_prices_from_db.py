# -*- coding: utf-8 -*-
"""
sync_latest_prices_from_db.py
콜라겐랩 물류DB(N:\공유\공유받은\로지스랩)본사\콜라겐랩 일일DB\콜라겐랩_물류DB.sqlite)의
sales_daily 테이블에서 최신 품목 단가를 조회하여:
1. 최신_품목단가_마스터.json 생성
2. 구글시트_품목목록_업로드용.csv 생성
3. 2_Index.html.txt 내 DEFAULT_ITEMS_LIST / fallback items 업데이트
4. 1_Code.gs.txt 내 masterItems 업데이트
"""
import sqlite3, os, json, sys, re

DB_PATH = r'N:/공유/공유받은/로지스랩)본사/콜라겐랩 일일DB/콜라겐랩_물류DB.sqlite'

if not os.path.exists(DB_PATH):
    print(f"ERROR: DB 파일을 찾을 수 없습니다: {DB_PATH}")
    sys.exit(1)

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

cur.execute("""
SELECT 품목코드, 품명, 규격, 단위, 단가, MAX(매출일자) as 최근일자
FROM sales_daily
WHERE 단가 > 0 AND 품목코드 NOT IN ('700', '701', '440', '441', '442', '602')
GROUP BY 품목코드
ORDER BY CAST(품목코드 AS INTEGER) ASC, 품목코드 ASC
""")
rows = cur.fetchall()
print(f"[1/4] 콜라겐랩 물류DB에서 유효 품목 {len(rows)}개 조회 완료.")

items = []
gs_rows = []
for r in rows:
    code = str(r[0]).strip()
    name = str(r[1]).strip()
    spec = str(r[2] or '').strip()
    unit = str(r[3] or 'EA').strip()
    price = int(round(r[4]))
    is_weight = ('(R)' in name or '(r)' in name or unit == 'kg' or '(r)' in spec.lower())
    
    items.append({
        'code': code,
        'name': name,
        'spec': spec,
        'unit': unit,
        'price': price,
        'isWeightItem': is_weight,
        'lastDate': r[5]
    })
    gs_rows.append([code, name, spec, unit, price, 'Y' if is_weight else 'N'])

# JSON 저장
with open('최신_품목단가_마스터.json', 'w', encoding='utf-8') as f:
    json.dump(items, f, ensure_ascii=False, indent=2)
print("  -> 최신_품목단가_마스터.json 저장 완료")

# 구글 시트 업로드용 CSV 저장
with open('구글시트_품목목록_업로드용.csv', 'w', encoding='utf-8-sig') as f:
    f.write('품목코드,품명,규격,단위,공급단가(VAT별도),중량(kg)입력품목여부(Y/N)\n')
    for g in gs_rows:
        safe_name = f'"{g[1]}"' if ',' in g[1] else g[1]
        safe_spec = f'"{g[2]}"' if ',' in g[2] else g[2]
        f.write(f'{g[0]},{safe_name},{safe_spec},{g[3]},{g[4]},{g[5]}\n')
print("  -> 구글시트_품목목록_업로드용.csv 저장 완료")

# 2_Index.html.txt 내 items fallback 업데이트
with open('2_Index.html.txt', 'r', encoding='utf-8') as f:
    html = f.read()

# getLocalFallbackData 내 items 배열 찾기
fallback_items_json = json.dumps(items[:60], ensure_ascii=False, indent=10)
# 정규식으로 items: [...] 교체
pattern = r'items:\s*\[[\s\S]*?\](?=,\s*notifications)'
match = re.search(pattern, html)
if match:
    replacement = f"items: {fallback_items_json}"
    html = html[:match.start()] + replacement + html[match.end():]
    with open('2_Index.html.txt', 'w', encoding='utf-8') as f:
        f.write(html)
    print("  -> 2_Index.html.txt 내 최신 품목 단가 60종 fallback 업데이트 완료!")
else:
    print("  WARNING: 2_Index.html.txt 내 fallback items 패턴을 찾지 못했습니다.")

# 1_Code.gs.txt 내 masterItems 업데이트
with open('1_Code.gs.txt', 'r', encoding='utf-8') as f:
    gs = f.read()

master_items_json = json.dumps(gs_rows[:60], ensure_ascii=False)
pattern_gs = r'const masterItems = \[[\s\S]*?\];'
match_gs = re.search(pattern_gs, gs)
if match_gs:
    gs = gs[:match_gs.start()] + f"const masterItems = {master_items_json};" + gs[match_gs.end():]
    with open('1_Code.gs.txt', 'w', encoding='utf-8') as f:
        f.write(gs)
    print("  -> 1_Code.gs.txt 내 masterItems 업데이트 완료!")
else:
    print("  WARNING: 1_Code.gs.txt 내 masterItems 패턴을 찾지 못했습니다.")

print("[성공] 모든 최신 품목 단가 동기화 완료!")
