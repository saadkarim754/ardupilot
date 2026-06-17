import json
import re

with open('/mnt/c/Users/ABID COMPUTERS/Desktop/SCH_VERSION5_STM_2026-06-12.json', 'r') as f:
    text = f.read()
    lines = re.split(r'","|"\s*,\s*"', text)

for line in lines:
    if line.startswith('LIB~') and ('1225~-180' in line or '1345~-290' in line):
        print(line[:250])
