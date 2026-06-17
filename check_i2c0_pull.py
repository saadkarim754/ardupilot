import json
import re

with open('/mnt/c/Users/ABID COMPUTERS/Desktop/SCH_VERSION5_STM_2026-06-12.json', 'r') as f:
    text = f.read()
    lines = re.split(r'","|"\s*,\s*"', text)

for line in lines:
    if line.startswith('F~part_netLabel') and ('I2C0' in line):
        print(line[:200])
    if line.startswith('W~'):
        parts = line.split('~')
        if '930 -1085' in parts[1] or '930 -1075' in parts[1] or '1445 -260' in parts[1] or '1445 -240' in parts[1]:
            print(f"Wire I2C0: {line[:100]}")
