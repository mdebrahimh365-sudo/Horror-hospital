#!/usr/bin/env python3
"""Run inside app/ after `npx cap add android`: landscape, full screen, own icon, own MainActivity."""
import pathlib, re, shutil

here = pathlib.Path(__file__).resolve().parent
a = here / 'android' / 'app' / 'src' / 'main'

# 1) landscape + notch
m = a / 'AndroidManifest.xml'
t = m.read_text(encoding='utf-8')
if 'screenOrientation' not in t:
    t = t.replace('<activity', '<activity\n            android:screenOrientation="sensorLandscape"', 1)
m.write_text(t, encoding='utf-8')

# 2) full-screen theme (+ draw under the camera notch)
s = a / 'res' / 'values' / 'styles.xml'
t = s.read_text(encoding='utf-8')
extra = ('<item name="android:windowFullscreen">true</item>'
         '<item name="android:windowLayoutInDisplayCutoutMode">shortEdges</item>'
         '<item name="android:windowBackground">@color/sw_icon_bg</item>')
t = re.sub(r'(<style name="AppTheme\.NoActionBar"[^>]*>)', lambda g: g.group(1) + extra, t, count=1)
s.write_text(t, encoding='utf-8')

# 3) launcher icon
res = a / 'res'
src = here / 'res'
for d in src.glob('mipmap-*'):
    (res / d.name).mkdir(exist_ok=True)
    for f in d.iterdir():
        shutil.copy(f, res / d.name / f.name)
(res / 'values').mkdir(exist_ok=True)
shutil.copy(src / 'values' / 'sw_colors.xml', res / 'values' / 'sw_colors.xml')
any26 = res / 'mipmap-anydpi-v26'
any26.mkdir(exist_ok=True)
for n in ('ic_launcher', 'ic_launcher_round'):
    (any26 / (n + '.xml')).write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
        '    <background android:drawable="@color/sw_icon_bg"/>\n'
        '    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>\n</adaptive-icon>\n', encoding='utf-8')

# 4) MainActivity (full screen, screen stays on)
for java in (a / 'java').rglob('MainActivity.java'):
    code = (here / 'MainActivity.java').read_text(encoding='utf-8')
    pkg = re.search(r'^package\s+([\w.]+);', java.read_text(encoding='utf-8'), re.M).group(1)
    java.write_text(re.sub(r'^package\s+[\w.]+;', 'package ' + pkg + ';', code, count=1, flags=re.M), encoding='utf-8')
print('android project patched')
