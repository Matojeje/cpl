#!/usr/bin/env python3
"""
Generate a CSV of namedays (Czech, German, Polish, Italian, Swedish) plus English equivalents.
- CSV column delimiter: semicolon (;)
- Multiple names within a column: pipe (|)

Sources (raw JSON):
- Czech, Italian, Polish: https://raw.githubusercontent.com/radoone/nameday-mcp/main/src/data/{cz,it,pl}.json
- German/Swedish/US(English): https://raw.githubusercontent.com/xnekv03/nameday-api/master/json/namedays.json

Run: python3 scripts/generate_namedays_csv.py
Output: namedays_365+leap.csv (written into current working directory)
"""

import json
import urllib.request
import calendar

RAW_RADOONE = "https://raw.githubusercontent.com/radoone/nameday-mcp/main/src/data/{country}.json"
RAW_XNEKV = "https://raw.githubusercontent.com/xnekv03/nameday-api/master/json/namedays.json"

OUT_CSV = "namedays_365+leap.csv"

COUNTRY_FILES = {
    "cz": RAW_RADOONE.format(country="cz"),
    "it": RAW_RADOONE.format(country="it"),
    "pl": RAW_RADOONE.format(country="pl"),
}

# helper fetch

def fetch_json(url):
    with urllib.request.urlopen(url) as resp:
        data = resp.read()
    return json.loads(data.decode('utf-8'))


def first_from_list(v):
    if not v:
        return ""
    if isinstance(v, list):
        for x in v:
            if isinstance(x, str) and x.strip():
                return x.strip()
        return ""
    if isinstance(v, str):
        parts = [p.strip() for p in v.split(',') if p.strip()]
        return parts[0] if parts else ""
    return str(v)


print("Fetching source data...")
# fetch radoone country files
radoone = {}
for c, url in COUNTRY_FILES.items():
    try:
        data = fetch_json(url)
        radoone[c] = data
        print(f"Fetched {c} from {url}")
    except Exception as e:
        print(f"Error fetching {c} from {url}: {e}")
        radoone[c] = {}

# fetch xnekv (array of objects with day/month and country fields)
try:
    namedays_all = fetch_json(RAW_XNEKV)
    print(f"Fetched xnekv namedays from {RAW_XNEKV}")
except Exception as e:
    print(f"Error fetching xnekv namedays: {e}")
    namedays_all = []

# build map for de, se, us by MM-DD
x_map = {}
for obj in namedays_all:
    day = obj.get('day')
    month = obj.get('month')
    if not day or not month:
        continue
    mm = f"{month:02d}-{day:02d}"
    x_map[mm] = obj

# prepare CSV
header = ["MM-DD", "Czech", "German", "Polish", "Italian", "Swedish", "English"]
rows = [";".join(header)]

# iterate all dates including Feb 29
for month in range(1, 13):
    # ensure Feb has 29
    ndays = 29 if month == 2 else calendar.monthrange(2021, month)[1]
    for day in range(1, ndays+1):
        mmdd = f"{month:02d}-{day:02d}"
        # Czech
        cz_name = first_from_list(radoone.get('cz', {}).get(mmdd, []))
        # Polish
        pl_name = first_from_list(radoone.get('pl', {}).get(mmdd, []))
        # Italian
        it_name = first_from_list(radoone.get('it', {}).get(mmdd, []))
        # German, Swedish, English from x_map
        de_entry = x_map.get(mmdd, {}).get('de', '')
        se_entry = x_map.get(mmdd, {}).get('se', '')
        us_entry = x_map.get(mmdd, {}).get('us', '')
        de_name = first_from_list(de_entry)
        se_name = first_from_list(se_entry)
        en_name = first_from_list(us_entry)

        # build row; keep empty where no name
        cols = [mmdd, cz_name, de_name, pl_name, it_name, se_name, en_name]
        # sanitize semicolons
        safe_cols = [c.replace(";", " ") if isinstance(c, str) else c for c in cols]
        rows.append(";".join(safe_cols))

# write file
with open(OUT_CSV, 'w', encoding='utf-8') as f:
    f.write('\n'.join(rows))

print(f"Wrote {len(rows)-1} date rows to {OUT_CSV}")
print("Sources:")
print("- https://github.com/radoone/nameday-mcp (src/data/*.json)")
print("- https://github.com/xnekv03/nameday-api (json/namedays.json)")
print("Run the script to regenerate the CSV if desired.")
