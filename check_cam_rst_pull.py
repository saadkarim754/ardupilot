import json
import re

with open('/mnt/c/Users/ABID COMPUTERS/Desktop/SCH_VERSION5_STM_2026-06-12.json', 'r') as f:
    text = f.read()
    lines = re.split(r'","|"\s*,\s*"', text)

for line in lines:
    if line.startswith('LIB~') or line.startswith('F~part_netLabel') or line.startswith('W~'):
        parts = line.split('~')
        if len(parts) >= 3:
            try:
                if 'W~' in line:
                    coords = parts[1].split(' ')
                    if '1345 -270' in parts[1] or '1345 -310' in parts[1] or '1345 -315' in parts[1]:
                        print(f"Wire near CAM-RST R: {line[:100]}")
                elif 'F~part_netLabel' in line:
                    c = parts[1].split('^^')[1].split('~')
                    x = float(c[0])
                    y = float(c[1])
                    if 1300 <= x <= 1400 and -350 <= y <= -250:
                        print(f"Netlabel near CAM-RST R: {parts[2]}")
                else:
                    x = float(parts[1])
                    y = float(parts[2])
                    if 1300 <= x <= 1400 and -350 <= y <= -250:
                        print(f"Component near CAM-RST: {line[:100]}")
            except:
                pass
