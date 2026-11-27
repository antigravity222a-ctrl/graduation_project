
import re

src = open(r'c:\Users\Elite\Desktop\graduation-web\front-end\aseel-senior.com\assets\colorCombos-vugQ5Xtz.js', 'r', encoding='utf-8').read()

def extract(pattern):
    m = re.search(pattern, src, re.DOTALL)
    return m.group(1) if m else ''

back  = extract(r'var t=`([\s\S]*?)`\s*,n=`')
front = extract(r',n=`([\s\S]*?)`\s*,r=`')
right = extract(r',r=`([\s\S]*?)`\s*,i=`')
left  = extract(r',i=`([\s\S]*?)`\s*;function')

back  = back.strip('\r\n')
front = front.strip('\r\n')
right = right.strip('\r\n')
left  = left.strip('\r\n')

header = """\
/**
 * jacket-svgs.js
 * Raw SVG template strings for the 4 jacket views.
 * Extracted from the front-end build asset: colorCombos-vugQ5Xtz.js
 *
 * Groups in each SVG that are colour-recolourable:
 *   #sleeves   - sleeve panels
 *   #ribbing   - collar / ribbing areas
 *   #rib_lines - cuff / ribbing stripe lines
 *   #body      - main jacket body
 *   #constant  - fixed elements (buttons, stitching) - do NOT recolour
 */
"""

out_path = r'c:\Users\Elite\Desktop\graduation-web\back-end\static\js\jacket-svgs.js'

with open(out_path, 'w', encoding='utf-8') as f:
    f.write(header)
    f.write('\n')
    f.write('const JACKET_SVG_BACK = `')
    f.write(back)
    f.write('`;\n\n')
    f.write('const JACKET_SVG_FRONT = `')
    f.write(front)
    f.write('`;\n\n')
    f.write('const JACKET_SVG_RIGHT = `')
    f.write(right)
    f.write('`;\n\n')
    f.write('const JACKET_SVG_LEFT = `')
    f.write(left)
    f.write('`;\n')

import os
print('Written:', os.path.getsize(out_path), 'bytes')
