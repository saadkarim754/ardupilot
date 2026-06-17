import json
import re

with open('/mnt/c/Users/ABID COMPUTERS/Desktop/SCH_VERSION5_STM_2026-06-12.json', 'r') as f:
    text = f.read()
    lines = re.split(r'","|"\s*,\s*"', text)

for line in lines:
    if 'F~part_netLabel' in line and '2V8C' in line:
        print(line[:200])
