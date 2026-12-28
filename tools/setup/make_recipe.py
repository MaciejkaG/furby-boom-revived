#!/usr/bin/env python3
"""usage: tools/setup/make_recipe.py   (maintainer only: needs the full project with original/ and work/ripout)

Writes recipe.xz, which setup.py uses to rebuild port/ from an IPA. For every file git tracks in port/ it
stores (as committed or staged) where to copy it from, or a patch holding only the changed parts. Files listed in OWN were written
for this project; they are in the public repository as they are, so the recipe leaves them out.
"""
import collections, fnmatch, json, lzma, os, struct, subprocess, sys, zipfile, glob, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from setup import ROOT, RECIPE, META_GUID, digest, mesh_parts, mesh_piece, read, walk, write

OWN = ['Assets/Editor', 'Assets/Editor.meta', 'Assets/Editor/*', 'Assets/Plugins/iOS.meta', 'Assets/Plugins/iOS/*', 'Assets/Plugins/LegacyUnity.dll*',
       'Assets/Plugins/Assembly-CSharp-firstpass/FurbyTest.cs*', 'Assets/Plugins/Assembly-CSharp-firstpass/Unibill/Impl/FurbyFreeStore.cs*',
       'Assets/Scripts/Assembly-CSharp/FurbyRevived.cs*', 'Assets/Scripts/Assembly-CSharp/LegacyGUI*.cs*',
       'Assets/Scripts/Assembly-CSharp/MMT/MobileMovieTexture.cs*', 'Assets/Scripts/Assembly-CSharp/Relentless/OldBundle.cs*', 'Packages/*']
ICON = 'Assets/AppIcon/AppIcon.png'
FOLDERS = {'game': ROOT + '/original/recovered/ExportedProject', 'bundled': ROOT + '/work/ripout/ExportedProject'}
BLOCK = 24


def own(path):
    return any(fnmatch.fnmatchcase(path, p) for p in OWN)


def tracked():
    out = subprocess.run(['git', 'ls-files', '-z', 'port'], cwd=ROOT, capture_output=True, check=True).stdout.decode()
    return [p[5:] for p in out.split('\0') if p]


def staged(paths):
    """Contents as git has them, so that unfinished edits in the working folder never get into the recipe."""
    p = subprocess.run(['git', 'cat-file', '--batch'], cwd=ROOT, input=''.join(f':port/{x}\n' for x in paths).encode(), capture_output=True, check=True).stdout
    out, pos = {}, 0
    for x in paths:
        end = p.index(b'\n', pos)
        n = int(p[pos:end].split()[2])
        out[x] = p[end + 1:end + 1 + n]
        pos = end + n + 2
    return out


def same(a, i, b, j):
    """Number of equal bytes from a[i] and b[j] on."""
    n, step = 0, 4096
    while step:
        x, y = a[i + n:i + n + step], b[j + n:j + n + step]
        if x == y and len(x) == step:
            n += step
        else:
            step //= 2
    return n


def patch(src, dst):
    """Describes dst as pieces of src [start, length] and new bytes [-1, length]."""
    index = {}
    for i in range(len(src) - BLOCK, -1, -BLOCK):
        index[src[i:i + BLOCK]] = i
    ops, new, j, lit, near = [], [], 0, 0, 0
    while j < len(dst):
        i = near + (j - lit) if src[near + j - lit:near + j - lit + BLOCK] == dst[j:j + BLOCK] else index.get(dst[j:j + BLOCK])
        if i is None or len(dst) - j < BLOCK:
            j += 1
            continue
        while i > 0 and j > lit and src[i - 1] == dst[j - 1]:
            i -= 1; j -= 1
        n = same(src, i, dst, j)
        if j > lit:
            ops.append([-1, j - lit]); new.append(dst[lit:j])
        ops.append([i, n])
        j += n; lit = j; near = i + n
    if len(dst) > lit:
        ops.append([-1, len(dst) - lit]); new.append(dst[lit:])
    return ops, b''.join(new)


def fit(a, b):
    """Least-squares matrix that turns the points a into the points b, row by row."""
    k, rows = len(a[0]), []
    for r in range(3):
        m = [[sum(p[i] * p[j] for p in a) + (1e-9 if i == j else 0) for j in range(k)] + [sum(p[i] * q[r] for p, q in zip(a, b))] for i in range(k)]
        for i in range(k):
            pivot = max(range(i, k), key=lambda x: abs(m[x][i])); m[i], m[pivot] = m[pivot], m[i]
            m[i] = [x / m[i][i] for x in m[i]]
            for x in range(k):
                if x != i: m[x] = [y - m[x][i] * z for y, z in zip(m[x], m[i])]
        rows += [row[k] for row in m]
    return rows


def split_mesh(d, combined):
    """Describes a mesh made by FurbyUnbatch.cs as a moved piece of one of the combined meshes."""
    data = re.search(rb'_typelessdata: ([0-9a-f]*)', d)[1]; index = re.search(rb'm_IndexBuffer: ([0-9a-f]*)', d)[1]
    raw = bytes.fromhex(data.decode()); n = len(raw) // 48; v = [struct.unpack_from('<12f', raw, i * 48) for i in range(n)]; best = None
    template = d.replace(data, b'@VERTEX@').replace(index, b'@INDEX@')
    for name in combined:
        text = read(FOLDERS['game'] + '/' + name); total, src, (p, no, t, u), _ = mesh_parts(text); st = len(src) // total
        for s in range(total - n + 1):
            if any(src[(s + i) * st + u:(s + i) * st + u + 8] != raw[i * 48 + 40:i * 48 + 48] for i in range(n)): continue
            at = lambda i, o, k: struct.unpack_from(f'<{k}f', src, (s + i) * st + o)
            move = fit([(*at(i, p, 3), 1) for i in range(n)], [x[:3] for x in v])
            turn = fit([at(i, o, 3) for i in range(n) for o in (no, t)], [y for x in v for y in (x[3:6], x[6:9])])
            out = bytes.fromhex(re.search(rb'_typelessdata: ([0-9a-f]*)', mesh_piece(text, s, n, move, turn, template))[1].decode())
            error = max(abs(x - y) for x, y in zip(struct.unpack(f'<{n * 12}f', out), struct.unpack(f'<{n * 12}f', raw)))
            if best is None or error < best[0]: best = (error, name, s, n, move, turn, template)
            if best[0] == error: best_index = re.search(rb'm_IndexBuffer: ([0-9a-f]*)', mesh_piece(text, s, n, move, turn, template))[1] == index
    assert best_index, 'triangle order differs'
    return best


def main():
    ipa = glob.glob(ROOT + '/original/*.ipa')[0]
    z = zipfile.ZipFile(ipa)
    data = {re.sub(r'^Payload/[^/]+\.app/Data/', '', n): n for n in z.namelist() if re.match(r'Payload/[^/]+\.app/Data/.*[^/]$', n)}
    inputs = {k: digest(z.read(n)) for k, n in sorted(data.items())}
    sources, by_name, content = {}, collections.defaultdict(list), {}
    for key, root in FOLDERS.items():
        for f in walk(root):
            if f.startswith('Assets/StreamingAssets/') or f.endswith('.meta'):
                continue
            by_name[os.path.basename(f)].append((key, f)); sources.setdefault(digest(read(root + '/' + f)), (key, f))
    for k, n in data.items():
        if k.startswith('Raw/'):
            sources.setdefault(digest(z.read(n)), ('raw', k[4:])); by_name[os.path.basename(k)].append(('raw', k[4:]))
    get = lambda s: z.read(data['Raw/' + s[1]]) if s[0] == 'raw' else read(FOLDERS[s[0]] + '/' + s[1])
    files, blob, stats, used = [], bytearray(), collections.Counter(), []
    big = []
    paths = tracked(); port = staged(paths)
    for path in paths:
        if own(path):
            stats['own'] += 1; continue
        d = port[path]; h = digest(d)
        if path == ICON:
            files.append([path, '', 'icon']); continue
        if h in sources:
            s = sources[h]; used.append(s); files.append([path, h, 'copy', *s]); stats['copy'] += 1; continue
        if path.startswith('Assets/Mesh/Unbatched/') and path.endswith('.asset'):
            error, *m, template = split_mesh(d, [f for _, f in by_name['Combined Mesh (root_ scene).asset'] + by_name['Combined Mesh (root_ scene)_0.asset']])
            print(path, 'largest error', error)
            files.append([path, '', 'mesh', *m, len(blob), len(template)]); blob += template; continue
        if path.startswith('Assets/Mesh/') and path.endswith('.asset'):
            # Unity re-saved some meshes in its newer format. The original works too, and Unity converts it on import.
            s = ('game', path); files.append([path, digest(get(s)), 'copy', *s]); stats['mesh'] += 1; continue
        near = [('game', path)] if ('game', path) in by_name[os.path.basename(path)] else []
        tail = path.lower().split('/')
        near += sorted((s for s in by_name[os.path.basename(path)] if s not in near), key=lambda s: -len(set(s[1].lower().replace('.unity3d', '').split('/')) & set(tail)))[:1]
        best = None
        if not path.endswith('.meta'):
            for s in near:
                ops, new = patch(get(s), d)
                if best is None or len(new) < len(best[2]):
                    best = (s, ops, new)
        if best and len(best[2]) < 0.9 * len(d):
            s, ops, new = best; used.append(s)
            files.append([path, h, 'patch', *s, len(blob), ops]); blob += new; stats['patch'] += 1; stats['patch bytes'] += len(new); big.append((len(new), len(d), path))
        else:
            files.append([path, h, 'new', len(blob), len(d)]); blob += d
            k = 'meta' if path.endswith('.meta') else 'new'; stats[k] += 1; stats[k + ' bytes'] += len(d)
            if k == 'new': big.append((len(d), len(d), path))
    ids = {}
    for key, root in FOLDERS.items():
        ids[key] = {f[:-5]: META_GUID.search(read(root + '/' + f))[1].decode() for f in walk(root) if f.endswith('.meta') and not f.startswith('Assets/StreamingAssets')}
    head = json.dumps({'input': inputs, 'guids': ids, 'files': files}, separators=(',', ':')).encode()
    write(RECIPE, lzma.compress(struct.pack('<Q', len(head)) + head + bytes(blob), preset=9 | lzma.PRESET_EXTREME))
    print(dict(stats), 'recipe', os.path.getsize(RECIPE))
    if '-v' in sys.argv:
        for b in sorted(big, reverse=True)[:60]: print(*b)


if __name__ == '__main__':
    main()
