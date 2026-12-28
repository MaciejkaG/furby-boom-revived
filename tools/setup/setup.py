#!/usr/bin/env python3
"""usage: tools/setup/setup.py <Furby Boom 1.9.0 .ipa> [--force] [--ripper <AssetRipper program>]

Rebuilds the Unity project in port/ from your own copy of the game. This repository has no
game files: it holds only a recipe that says how the port differs from the original.
Needs Python 3.9 or later, about 3 GB of free space, and internet the first time
(to download AssetRipper from its GitHub page).
"""
import argparse, hashlib, json, lzma, os, platform, re, shutil, struct, subprocess, sys, tarfile, time
import urllib.error, urllib.parse, urllib.request, zipfile, zlib
from html.parser import HTMLParser

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RECIPE = os.path.join(ROOT, 'tools', 'setup', 'recipe.xz')
WORK = os.path.join(ROOT, 'work', 'setup')
RIPPER_URL = 'https://github.com/AssetRipper/AssetRipper/releases/download/2.1.0/'
RIPPER = {
    ('Darwin', 'arm64'): ('AssetRipper_mac_arm64.tar.xz', '5239ba0e8cad832d8c2fd591edd05b440cec4ffe7a1d07e0e00c7bdcb8cac604'),
    ('Darwin', 'x86_64'): ('AssetRipper_mac_x64.tar.xz', '07b9e86671855eb68ac839ce8f350cf956cc742066c3135c5433a93eff273df3'),
    ('Linux', 'aarch64'): ('AssetRipper_linux_arm64.tar.xz', 'dd76a8b76c2dbecfcf36582035c70c8a4ce01b80409eaec8f0f67cc2429939f5'),
    ('Linux', 'x86_64'): ('AssetRipper_linux_x64.tar.xz', 'e16805bfc0161f5dd5387c2e8575c8ba3de871b7cb14c2410a9f74df3fa55e6f'),
    ('Windows', 'ARM64'): ('AssetRipper_win_arm64.zip', '5ea7e2d835bb1be3b10832f7ba3954bf1d167d66bbb86ede8fc302cda16c04bd'),
    ('Windows', 'AMD64'): ('AssetRipper_win_x64.zip', 'a564709cf6f18ab649958c9d3673ff43bc90cd38d69380d8900598d98fc5040d'),
}
GUID = re.compile(rb'(?<![0-9a-f])[0-9a-f]{32}(?![0-9a-f])')
META_GUID = re.compile(rb'^guid: ([0-9a-f]{32})', re.M)
TEXT = ('.asset', '.mat', '.prefab', '.unity', '.anim', '.controller', '.guiskin', '.physicMaterial',
        '.renderTexture', '.cubemap', '.fontsettings', '.mask', '.overrideController')


def stop(message):
    sys.exit('\nStopped: ' + message)


def read(path):
    with open(path, 'rb') as f:
        return f.read()


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(data)


def digest(data):
    return hashlib.sha256(data).hexdigest()[:32]


def walk(root):
    for d, _, files in os.walk(root):
        for f in files:
            yield os.path.relpath(os.path.join(d, f), root).replace(os.sep, '/')


def load_recipe():
    raw = lzma.decompress(read(RECIPE))
    n = struct.unpack('<Q', raw[:8])[0]
    return json.loads(raw[8:8 + n]), memoryview(raw)[8 + n:]


# --- the game file ---

def unpack(path, recipe):
    """Checks the IPA against the recipe and unpacks its Data folder. Returns that folder."""
    try:
        z = zipfile.ZipFile(path)
    except (OSError, zipfile.BadZipFile) as e:
        stop(f'cannot read {path}: {e}')
    names = z.namelist()
    if 'AndroidManifest.xml' in names:
        stop('this is an Android .apk. Only the iPhone .ipa works for now: the recipe was made from it,\n'
             "and the Android version's files are different.")
    data = {}
    for n in names:
        m = re.match(r'Payload/[^/]+\.app/Data/(.+[^/])$', n)
        if m and '..' not in n.split('/'):
            data[m[1]] = n
    if not data:
        stop('this is not an iPhone app made with Unity (no Payload/*.app/Data folder inside).')
    root = os.path.join(WORK, 'ipa', 'Payload', 'FurbyBoom.app')
    print(f'Checking and unpacking {len(recipe["input"])} files...')
    wrong = []
    for name, want in recipe['input'].items():
        content = z.read(data[name]) if name in data else b''
        if digest(content) != want:
            wrong.append(name)
            continue
        write(os.path.join(root, 'Data', *name.split('/')), content)
    if wrong:
        stop(f'{len(wrong)} files are missing or different, such as {wrong[0]}.\n'
             'The recipe only fits version 1.9.0 for iPhone and iPad. A modified copy does not work either.')
    icons = [z.read(n) for n in names if re.search(r'\.app/AppIcon[^/]*\.png$', n)]
    return os.path.join(root, 'Data'), icons


def plain_png(data):
    """Apple stores app icons in its own PNG variant. Returns (size, normal PNG)."""
    pos, idat, w, h, apple = 8, b'', 0, 0, False
    while pos < len(data):
        n, kind = struct.unpack('>I4s', data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + n]
        pos += 12 + n
        if kind == b'CgBI':
            apple = True
        elif kind == b'IHDR':
            w, h, depth, color = struct.unpack('>IIBB', body[:10])
        elif kind == b'IDAT':
            idat += body
    if not apple:
        return w, data
    if (depth, color) != (8, 6):
        return 0, b''
    raw, stride = zlib.decompress(idat, -15), w * 4
    prev, out = bytearray(stride), bytearray()
    for y in range(h):
        f = raw[y * (stride + 1)]
        line = bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        for i in range(stride):
            a = line[i - 4] if i > 3 else 0
            b, c = prev[i], prev[i - 4] if i > 3 else 0
            if f == 1: line[i] = (line[i] + a) & 255
            elif f == 2: line[i] = (line[i] + b) & 255
            elif f == 3: line[i] = (line[i] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        prev = line
        fixed = bytearray(line)
        fixed[0::4], fixed[2::4] = line[2::4], line[0::4]
        out += b'\0' + fixed
    chunk = lambda k, d: struct.pack('>I', len(d)) + k + d + struct.pack('>I', zlib.crc32(k + d))
    return w, b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(bytes(out), 9)) + chunk(b'IEND', b'')


# --- AssetRipper ---

def get_ripper():
    key = (platform.system(), platform.machine())
    if key not in RIPPER:
        stop(f'there is no AssetRipper for {key[0]} on {key[1]}.')
    name, want = RIPPER[key]
    folder = os.path.join(WORK, 'ripper')
    exe = os.path.join(folder, 'AssetRipper.GUI.Free' + ('.exe' if key[0] == 'Windows' else ''))
    if os.path.exists(exe):
        return exe
    print('Downloading AssetRipper 2.1.0 from GitHub...')
    try:
        with urllib.request.urlopen(RIPPER_URL + name, timeout=120) as r:
            data = r.read()
    except OSError as e:
        stop(f'the download failed: {e}')
    if hashlib.sha256(data).hexdigest() != want:
        stop('the AssetRipper download is damaged or not the expected version.')
    archive = os.path.join(WORK, name)
    write(archive, data)
    if name.endswith('.zip'):
        with zipfile.ZipFile(archive) as z:
            z.extractall(folder)
    else:
        with tarfile.open(archive) as t:
            t.extractall(folder)
    os.remove(archive)
    if not os.path.exists(exe):
        stop(f'AssetRipper was unpacked, but {exe} is missing.')
    return exe


class Settings(HTMLParser):
    """Collects the current values of AssetRipper's settings form."""
    def __init__(self):
        super().__init__()
        self.values, self.select = {}, None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'input' and a.get('name'):
            if a.get('type') != 'checkbox':
                self.values[a['name']] = a.get('value') or ''
            elif 'checked' in a:
                self.values[a['name']] = a.get('value') or 'on'
        elif tag == 'select':
            self.select = a.get('name')
        elif tag == 'option' and self.select and ('selected' in a or self.select not in self.values):
            self.values[self.select] = a.get('value', '')


def export(exe, port, source, target, bundles):
    """Starts one AssetRipper export and returns a function that waits for it."""
    base = f'http://127.0.0.1:{port}'
    shutil.rmtree(target, ignore_errors=True)
    os.makedirs(target)
    p = subprocess.Popen([exe, '--headless', '--port', str(port), '--log-path', target + '.log'],
                         cwd=os.path.dirname(exe), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def post(path, fields):
        with urllib.request.urlopen(base + path, urllib.parse.urlencode(fields).encode(), timeout=1800) as r:
            r.read()

    def run():
        try:
            for _ in range(120):
                if p.poll() is not None:
                    stop(f'AssetRipper did not start. See {target}.log')
                try:
                    page = urllib.request.urlopen(base + '/Settings/Edit', timeout=10).read().decode()
                    break
                except OSError:
                    time.sleep(0.5)
            else:
                stop('AssetRipper did not answer.')
            if bundles:
                s = Settings()
                s.feed(page)
                s.values['BundledAssetsExportMode'] = 'GroupByBundleName'
                post('/Settings/Update', s.values)
            post('/LoadFolder', {'path': source})
            post('/Export/UnityProject', {'path': target})
        except urllib.error.URLError as e:
            stop(f'AssetRipper failed: {e}. See {target}.log')
        finally:
            p.terminate()
            p.wait()
        if not os.path.isdir(os.path.join(target, 'ExportedProject', 'Assets')):
            stop(f'AssetRipper exported nothing. See {target}.log')
        return os.path.join(target, 'ExportedProject')
    return run


def bundle_input(data, folder):
    """The 315 old asset bundles and the game's code, side by side, as AssetRipper needs them."""
    shutil.rmtree(folder, ignore_errors=True)
    os.makedirs(folder)
    managed = os.path.join(data, 'Managed')
    for f in os.listdir(managed):
        if f.endswith('.dll'):
            shutil.copy(os.path.join(managed, f), folder)
    bundles = os.path.join(data, 'Raw', 'Generated', 'iPhone')
    for f in walk(bundles):
        if f.endswith('.unity3d'):
            shutil.copy(os.path.join(bundles, *f.split('/')), os.path.join(folder, f.replace('/', '__')))


# --- rebuilding ---

def mesh_parts(text):
    """(vertex count, vertex bytes, offsets of position/normal/tangent/UV, indices) of a mesh file. All values are 32-bit floats."""
    count = int(re.search(rb'm_VertexCount: (\d+)', text)[1])
    data = bytes.fromhex(re.search(rb'_typelessdata: ([0-9a-f]*)', text)[1].decode())
    index = bytes.fromhex(re.search(rb'm_IndexBuffer: ([0-9a-f]*)', text)[1].decode())
    channels = [(int(o), int(d)) for o, d in re.findall(rb'- stream: \d+\s+offset: (\d+)\s+format: \d+\s+dimension: (\d+)', text)]
    # Unity 4 order: position, normal, color, UV, UV2, tangent
    return count, data, [channels[i][0] for i in (0, 1, 5, 3)], struct.unpack(f'<{len(index) // 2}H', index)


def mesh_piece(text, start, count, move, turn, template):
    """Unity 4 merged some meshes into one, placed in the scene. Cuts one out again and moves it back to its own origin."""
    total, data, (p, n, t, u), index = mesh_parts(text)
    stride, out = len(data) // total, bytearray()

    def turned(v):
        w = [sum(turn[r * 3 + c] * v[c] for c in range(3)) for r in range(3)]
        size = sum(x * x for x in w) ** 0.5 or 1
        return [x / size for x in w]
    for i in range(start, start + count):
        at = lambda o, k: struct.unpack_from(f'<{k}f', data, i * stride + o)
        v, tangent = at(p, 3), at(t, 4)
        out += struct.pack('<12f', *(sum(move[r * 4 + c] * v[c] for c in range(3)) + move[r * 4 + 3] for r in range(3)),
                           *turned(at(n, 3)), *turned(tangent), tangent[3], *at(u, 2))
    piece = [i - start for i in index if start <= i < start + count]
    return template.replace(b'@INDEX@', struct.pack(f'<{len(piece)}H', *piece).hex().encode()).replace(b'@VERTEX@', bytes(out).hex().encode())


class Sources:
    """The files the recipe copies from. AssetRipper invents new asset IDs on every run, so this puts the recorded ones back."""
    def __init__(self, folders, guids):
        self.folders, self.map, self.last = folders, {}, (None, None)
        for key, paths in guids.items():
            for path, guid in paths.items():
                try:
                    m = META_GUID.search(read(self.path(key, path + '.meta')))
                except OSError:
                    stop(f'AssetRipper did not produce {path}.')
                self.map[m[1]] = guid.encode()

    def path(self, key, name):
        return os.path.join(self.folders[key], *name.split('/'))

    def get(self, key, name):
        if self.last[0] != (key, name):
            data = read(self.path(key, name))
            if name.endswith(TEXT):
                data = GUID.sub(lambda m: self.map.get(m[0], m[0]), data)
            self.last = ((key, name), data)
        return self.last[1]


def rebuild(recipe, blob, sources, icons, out):
    failed = []
    for i, (path, want, kind, *rest) in enumerate(recipe['files']):
        if kind == 'copy':
            data = sources.get(*rest)
        elif kind == 'new':
            data = bytes(blob[rest[0]:rest[0] + rest[1]])
        elif kind == 'patch':
            key, name, pos, ops = rest
            src, parts = sources.get(key, name), []
            for start, n in ops:
                if start < 0:
                    parts.append(blob[pos:pos + n])
                    pos += n
                else:
                    parts.append(src[start:start + n])
            data = b''.join(parts)
        elif kind == 'mesh':
            name, start, count, move, turn, pos, n = rest
            data = mesh_piece(sources.get('game', name), start, count, move, turn, bytes(blob[pos:pos + n]))
        elif kind == 'icon':
            data = max(map(plain_png, icons), default=(0, b''))[1]
        if want and digest(data) != want:
            failed.append(path)
            continue
        write(os.path.join(out, *path.split('/')), data)
        if i % 2000 == 0:
            print(f'  {i} of {len(recipe["files"])}')
    if failed:
        stop(f'{len(failed)} files came out wrong, such as {failed[0]}. Please report this.')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('game', help='the .ipa file')
    ap.add_argument('--force', action='store_true', help='rebuild even if port/ is already filled. Overwrites your changes to game files there.')
    ap.add_argument('--ripper', help='use this AssetRipper 2.1.0 program instead of downloading it')
    ap.add_argument('--out', default=os.path.join(ROOT, 'port'), help=argparse.SUPPRESS)
    ap.add_argument('--keep', action='store_true', help='keep the temporary files in work/setup')
    a = ap.parse_args()
    if os.path.exists(os.path.join(a.out, 'Assets', 'Furby')) and not a.force:
        stop('port/ already holds the game. Use --force to rebuild it; that overwrites your changes to game files there.')
    if shutil.disk_usage(ROOT).free < 3e9:
        stop('less than 3 GB of free disk space.')
    recipe, blob = load_recipe()
    data, icons = unpack(a.game, recipe)
    exe = os.path.abspath(a.ripper) if a.ripper else get_ripper()
    bundle_input(data, os.path.join(WORK, 'bundles'))
    print('Exporting the game with AssetRipper (about a minute)...')
    # One after the other: together they need twice the memory.
    main_project = export(exe, 47821, os.path.join(WORK, 'ipa'), os.path.join(WORK, 'game'), False)()
    bundle_project = export(exe, 47822, os.path.join(WORK, 'bundles'), os.path.join(WORK, 'bundled'), True)()
    print('Rebuilding the port...')
    sources = Sources({'game': main_project, 'bundled': bundle_project, 'raw': os.path.join(data, 'Raw')}, recipe['guids'])
    rebuild(recipe, blob, sources, icons, a.out)
    if not a.keep:
        for f in ('ipa', 'bundles', 'game', 'bundled'):
            shutil.rmtree(os.path.join(WORK, f), ignore_errors=True)
    print(f'Done: {len(recipe["files"])} files in {a.out}, all checked. Next: docs/BUILDING.md')


if __name__ == '__main__':
    main()
