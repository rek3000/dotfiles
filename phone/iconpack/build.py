#!/usr/bin/env python3
"""Build "Nothing Lucent" icon pack APK from the apps installed on the phone.

  ./build.py [--install] [--serial ID]

1. adb: list launcher activities
2. glyph per app: Lawnicons SVG (by component, then package), else extracted from the APK
3. render translucent tiles (render.py)
4. aapt2 link + zipalign + apksigner (debug key), optional adb install
Needs: adb, Android SDK build-tools + platform, rsvg-convert, python3-pillow, numpy, git.
"""
import argparse, glob, json, os, re, shutil, subprocess, sys, zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from render import compose, raster_mask, svg_mask, tile  # noqa: E402

PKG = 'dev.rek.nothing.lucent'
LABEL = 'Nothing Lucent'
CACHE = Path(os.environ.get('XDG_CACHE_HOME', Path.home() / '.cache')) / 'nothing-lucent'
SDK = Path(os.environ.get('ANDROID_HOME', Path.home() / 'Android/Sdk'))
OVERRIDES = json.loads((HERE / 'overrides.json').read_text())


def sh(*a, **k):
    return subprocess.run(a, check=True, capture_output=True, text=True, **k).stdout


def tool(name):
    return str(sorted(glob.glob(str(SDK / 'build-tools/*' / name)))[-1])


def adb(*a):
    return sh('adb', *(['-s', ARGS.serial] if ARGS.serial else []), *a)


def components():
    out = adb('shell', 'cmd', 'package', 'query-activities', '--brief',
              '-a', 'android.intent.action.MAIN', '-c', 'android.intent.category.LAUNCHER')
    res = []
    for line in out.splitlines():
        line = line.strip()
        if re.fullmatch(r'[\w.]+/[\w.$]+', line):
            pkg, act = line.split('/')
            res.append((pkg, pkg + act if act.startswith('.') else act))
    return res


def lawnicons():
    d = CACHE / 'lawnicons'
    if not d.exists():
        sh('git', 'clone', '-q', '--depth', '1', '--filter=blob:none', '--sparse',
           'https://github.com/LawnchairLauncher/lawnicons.git', str(d))
        sh('git', '-C', str(d), 'sparse-checkout', 'set', '--no-cone', '/svgs/', '/app/assets/appfilter.xml')
    af = (d / 'app/assets/appfilter.xml').read_text()
    bycomp, bypkg = {}, {}
    for comp, dr in re.findall(r'component="ComponentInfo\{([^}]+)\}"\s+drawable="([^"]+)"', af):
        bycomp[comp] = dr
        bypkg.setdefault(comp.split('/')[0], dr)
    return d / 'svgs', bycomp, bypkg


# ---- APK icon extraction -------------------------------------------------
DENS = ['xxxhdpi', 'xxhdpi', 'xhdpi', 'hdpi', 'mdpi', 'nodpi', 'anydpi']


def apk_icon(pkg):
    """Return (path to raster, kind) where kind is 'fg' or 'full'."""
    aapt = tool('aapt2')
    apk = CACHE / 'apks' / f'{pkg}.apk'
    apk.parent.mkdir(parents=True, exist_ok=True)
    if not apk.exists():
        path = [l[8:] for l in adb('shell', 'pm', 'path', pkg).split() if l.endswith('base.apk')][0]
        adb('pull', path, str(apk))
    badging = sh(aapt, 'dump', 'badging', str(apk))
    icon = re.findall(r"application-icon-\d+:'([^']+)'", badging)[-1]
    z = zipfile.ZipFile(apk)
    kind, f = 'full', icon
    if icon.endswith('.xml'):
        x = sh(aapt, 'dump', 'xmltree', '--file', icon, str(apk))
        f = None
        m = re.search(r'foreground.*?drawable\(0x01010199\)=@(0x[0-9a-f]+)', x, re.S)
        if 'adaptive-icon' in x and m:
            table = sh(aapt, 'dump', 'resources', str(apk))
            blk = re.search(rf'resource {m.group(1)} .*?(?=\n\s+resource |\Z)', table, re.S)
            files = re.findall(r'\((\S*)\) \(file\) (\S+)', blk.group(0)) if blk else []
            files.sort(key=lambda q: min([i for i, d in enumerate(DENS) if d in q[0]] or [9]))
            f = next((p for _, p in files if not p.endswith('.xml')), None)
            kind = 'fg'
        if not f:  # vector foreground: fall back to any legacy raster launcher icon
            r = sorted(n for n in z.namelist()
                       if re.search(r'mipmap-xxx?hdpi.*/ic_launcher(_round)?\.(png|webp)$', n))
            if not r:
                return None, None
            f, kind = r[0], 'full'
    out = CACHE / 'src' / f'{pkg}{Path(f).suffix}'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(z.read(f))
    return out, kind


# ---- APK build -----------------------------------------------------------
MANIFEST = f'''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="{PKG}"
    android:versionCode="{{vc}}" android:versionName="1.{{vc}}">
  <uses-sdk android:minSdkVersion="26" android:targetSdkVersion="35"/>
  <application android:label="{LABEL}" android:icon="@drawable/lucent_icon" android:hasCode="false">
    <activity android:name=".Pack" android:exported="true" android:label="{LABEL}">
      <intent-filter>
        <action android:name="org.adw.launcher.THEMES"/>
        <action android:name="com.novalauncher.THEME"/>
        <action android:name="com.gau.go.launcherex.theme"/>
        <action android:name="com.dlto.atom.launcher.THEME"/>
        <action android:name="org.adw.launcher.icons.ACTION_PICK_ICON"/>
        <category android:name="android.intent.category.DEFAULT"/>
      </intent-filter>
      <intent-filter>
        <action android:name="android.intent.action.MAIN"/>
        <category android:name="com.anddoes.launcher.THEME"/>
        <category android:name="com.teslacoilsw.launcher.THEME"/>
      </intent-filter>
    </activity>
  </application>
</manifest>
'''


def drawable_name(pkg):
    return 'l_' + re.sub(r'[^a-z0-9_]', '_', pkg.lower())


def main():
    comps = components()
    svgs, bycomp, bypkg = lawnicons()
    work = CACHE / 'build'
    shutil.rmtree(work, ignore_errors=True)
    dr = work / 'res/drawable-nodpi'
    dr.mkdir(parents=True)
    (work / 'res/xml').mkdir()
    (work / 'assets').mkdir()

    entries, seen, report = [], set(), []
    for pkg, act in comps:
        o = OVERRIDES.get(pkg, {})
        name = drawable_name(pkg)
        if pkg not in seen:
            seen.add(pkg)
            svg = o.get('svg') or bycomp.get(f'{pkg}/{act}') or bypkg.get(pkg)
            if svg:
                img, src = compose(svg_mask(svgs / f'{svg}.svg'), o.get('box', 0.5)), f'lawnicons:{svg}'
            else:
                path, kind = apk_icon(pkg)
                if not path:
                    report.append(f'SKIP {pkg} (vector-only icon, add an override)')
                    continue
                mode = o.get('mode', 'plate')
                img = compose(raster_mask(path, kind, mode), o.get('box', 0.5))
                src = f'apk:{kind}:{mode}'
            img.save(dr / f'{name}.png', optimize=True)
            report.append(f'{pkg:45s} {src}')
        entries.append(f'  <item component="ComponentInfo{{{pkg}/{act}}}" drawable="{name}"/>')

    tile().save(dr / 'lucent_back.png')
    compose(svg_mask(svgs / 'nothing_launcher.svg') if (svgs / 'nothing_launcher.svg').exists()
            else tile().getchannel('A')).save(dr / 'lucent_icon.png')
    appfilter = ('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n'
                 '  <iconback img1="lucent_back"/>\n  <scale factor="0.55"/>\n'
                 + '\n'.join(entries) + '\n</resources>\n')
    (work / 'res/xml/appfilter.xml').write_text(appfilter)
    (work / 'assets/appfilter.xml').write_text(appfilter)
    drawable_xml = ('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n  <version>1</version>\n'
                    '  <category title="All"/>\n'
                    + ''.join(f'  <item drawable="{p.stem}"/>\n' for p in sorted(dr.glob('l_*.png')))
                    + '</resources>\n')
    (work / 'res/xml/drawable.xml').write_text(drawable_xml)
    (work / 'assets/drawable.xml').write_text(drawable_xml)

    vc = int(subprocess.run(['date', '+%y%m%d%H'], capture_output=True, text=True).stdout)
    (work / 'AndroidManifest.xml').write_text(MANIFEST.format(vc=vc))

    aapt = tool('aapt2')
    jar = sorted(glob.glob(str(SDK / 'platforms/android-*/android.jar')))[-1]
    sh(aapt, 'compile', '--dir', str(work / 'res'), '-o', str(work / 'res.zip'))
    sh(aapt, 'link', '-o', str(work / 'unsigned.apk'), '-I', jar, '--manifest',
       str(work / 'AndroidManifest.xml'), '-A', str(work / 'assets'), str(work / 'res.zip'))
    sh(tool('zipalign'), '-f', '4', str(work / 'unsigned.apk'), str(work / 'aligned.apk'))
    out = HERE / 'nothing-lucent.apk'
    sh(tool('apksigner'), 'sign', '--ks', str(Path.home() / '.android/debug.keystore'),
       '--ks-pass', 'pass:android', '--out', str(out), str(work / 'aligned.apk'))
    print('\n'.join(report))
    print(f'\n{len(seen)} icons -> {out}')
    if ARGS.install:
        print(adb('install', '-r', str(out)).strip())


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--install', action='store_true', help='adb install the built APK')
    ap.add_argument('--serial', help='adb device serial')
    ARGS = ap.parse_args()
    main()
