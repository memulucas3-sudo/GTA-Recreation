"""Makes the textures of the app small to download without changing their size or format on the phone: every ASTC texture is encoded again so that its blocks repeat themselves as often as the eye allows.
   python3 textures.py <project copy> [strength 1.0] [names...]      called by apk.py on its copy of the project; finished textures are kept in build/rdo
   Needs build/c/rdo (see rdo.cpp)"""
import sys, os, re, glob, json, struct, hashlib, subprocess, zlib, time
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); KEEP = ROOT + '/build/rdo'; TOOL = ROOT + '/build/c/rdo'
A4, A8 = 35, 37                                                          # Image.FORMAT_ASTC_4x4 / 8x8
def heads(d):
    """The places of the block data in a .ctex or .ctexarray: [(offset, bytes, width, height, levels)], block size"""
    L = []; o = 36; n = struct.unpack('<I', d[8:12])[0] if d[:4] == b'GSTL' else 1; fmt = 0
    for _ in range(n):
        k, w, h, m, fmt = struct.unpack('<IHHII', d[o:o + 16]); o += 16
        if k or fmt not in (A4, A8): return [], 0
        b = 4 if fmt == A4 else 8; s = 0; x, y = w, h
        for _ in range(m + 1): s += ((x + b - 1) // b) * ((y + b - 1) // b) * 16; x = max(x // 2, 1); y = max(y // 2, 1)
        L.append((o, s, w, h, m + 1)); o += s
    return (L, b) if o == len(d) else ([], 0)
def jobs(P):
    """Every texture of the project copy that is stored in ASTC: (file, its pictures, how they were prepared)"""
    out = []
    for f in sorted(glob.glob(P + '/art/**/*.import', recursive=True)):
        t = open(f).read(); m = re.search(r'path\.astc="res://([^"]+)"', t); g = lambda k, d='false': (re.search(r'^' + k + r'=(.*)$', t, re.M) or [0, d])[1]
        if not m or not os.path.exists(P + '/' + m[1]): continue
        out.append((P + '/' + m[1], dict(files=[f[:-7]], size=0, across=int(g('slices/horizontal', '1')), down=int(g('slices/vertical', '1')), alpha=g('process/fix_alpha_border') == 'true', mips=g('mipmaps/generate') == 'true')))
    for n in ('people', 'cars'):
        q = ROOT + '/build/%s/atlas.json' % n
        for j in json.load(open(q)) if os.path.exists(q) else []:
            f = P + '/' + j['out'][6:]
            if os.path.exists(f): out.append((f, dict(files=j['files'], size=j['size'], across=1, down=1, alpha=False, mips=True)))
    return out
def sums(src, f):
    """the engine remembers a checksum of every imported file and would import the picture again if it did not fit"""
    P = f[:f.index('/.godot/')]; D = re.search(r'^dest_files=\[(.*)\]', open(src + '.import').read(), re.M)[1]; m = hashlib.md5()
    for q in re.findall(r'"res://([^"]+)"', D): m.update(open(P + '/' + q, 'rb').read())
    k = re.sub(r'(-[0-9a-f]{32}).*', r'\1.md5', f); t = open(k).read(); os.remove(k); open(k, 'w').write(re.sub(r'dest_md5="[0-9a-f]*"', 'dest_md5="%s"' % m.hexdigest(), t))
def one(f, j, S, threads=4):
    d = open(f, 'rb').read(); H, b = heads(d)
    if not H: return None
    key = hashlib.md5(('%s %s %d %.2f v3' % (sorted((k, v) for k, v in j.items() if k != 'files'), len(H), b, S)).encode() + b''.join(hashlib.md5(open(q, 'rb').read()).digest() for q in j['files'])).hexdigest(); os.makedirs(KEEP, exist_ok=True); c = KEEP + '/' + key; note = ''
    if not os.path.exists(c):
        raw = c + '.raw'; json.dump([dict(j, out=raw)], open(c + '.json', 'w')); r = subprocess.run(['godot', '--headless', '--path', ROOT + '/game', '-s', 'dev/rawmips.gd', '--', c + '.json'], capture_output=True, text=True).stdout; m = re.search(r'RAW \S+ (\d+) (\d+) (\d+) (\d+)', r)
        if not m or tuple(int(v) for v in m.groups()) != (len(H), H[0][2], H[0][3], H[0][4]): os.path.exists(raw) and os.remove(raw); return 'does not match its picture: %s against %s' % (m and m.groups(), (len(H), *H[0][2:]))
        r = subprocess.run([TOOL, str(b), str(S), str(threads), raw, c + '.tmp', *map(str, (H[0][2], H[0][3], H[0][4], len(H)))], capture_output=True, text=True); os.remove(raw); os.remove(c + '.json'); q = [l.split() for l in r.stdout.strip().split('\n')]
        if r.returncode or os.path.getsize(c + '.tmp') != sum(h[1] for h in H): return 'failed ' + r.stdout[-200:] + r.stderr[-200:]
        json.dump(q, open(c + '.txt', 'w')); os.rename(c + '.tmp', c)
    q = json.load(open(c + '.txt')); n = open(c, 'rb').read(); o = bytearray(d); at = 0
    for (a, s, *_) in H: o[a:a + s] = n[at:at + s]; at += s
    z = len(zlib.compress(d, 6)), len(zlib.compress(bytes(o), 6))
    if z[1] > z[0] * 0.97: return z[0], z[0], q
    os.remove(f); open(f, 'wb').write(o)                                  # the copy shares its files with the project: take the link away first
    if not j['size']: sums(j['files'][0], f)
    return z[0], z[1], q
if __name__ == '__main__':
    P = os.path.abspath(sys.argv[1]); S = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0; names = sys.argv[3:]; t0 = time.time(); A = B = 0
    for f, j in jobs(P):
        n = re.sub(r'-[0-9a-f]{32}.*', '', os.path.basename(f))
        if names and not any(w in n for w in names): continue
        r = one(f, j, S * (0.4 if '_skin_' in n or '_garb_' in n else 1.0))          # faces, hands and denim are seen from half a metre: less is taken from them
        if r is None: continue
        if isinstance(r, str): print('%-22s %s' % (n, r), flush=True); continue
        A += r[0]; B += r[1]; q = r[2]; print('%-22s %5.1f -> %5.1f MiB   PSNR %s -> %s   %.0f s' % (n, r[0] / 2 ** 20, r[1] / 2 ** 20, ' '.join('%.0f' % float(k[2]) for k in q[:8]), ' '.join('%.0f' % float(k[3]) for k in q[:8]), time.time() - t0), flush=True)
    print('textures %.1f -> %.1f MiB' % (A / 2 ** 20, B / 2 ** 20))
