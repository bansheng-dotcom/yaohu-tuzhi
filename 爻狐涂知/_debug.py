import sys
sys.path.insert(0, 'tests')
from fcfv_test import parse_table, DEGREES, CHANNELS
text = open(r"D:\卜算01\yaohu-tuzhi\爻狐涂知\examples\全术报告_20261212\厚解读\16_失物寻人_厚解读.md", encoding='utf-8').read()
rows = parse_table(text)
print(f"Parsed {len(rows)} rows")
for r in rows:
    ok_ch = any(c in r["channel"] for c in CHANNELS)
    ok_deg = r["degree"] in DEGREES
    if not ok_ch or not ok_deg:
        print(f"BAD {r['id']}: ch={r['channel']!r} ok_ch={ok_ch} deg={r['degree']!r} ok_deg={ok_deg}")
print("DEGREES:", DEGREES)
print("CHANNELS:", CHANNELS)
