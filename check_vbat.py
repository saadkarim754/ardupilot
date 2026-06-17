import json
import re

with open('/mnt/c/Users/ABID COMPUTERS/Desktop/SCH_VERSION5_STM_2026-06-12.json', 'r') as f:
    text = f.read()
    lines = re.split(r'","|"\s*,\s*"', text)

for line in lines:
    if 'VBAT' in line.upper() or 'BATT' in line.upper() or 'ADC' in line.upper():
        print(line[:250])
