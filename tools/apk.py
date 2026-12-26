"""Builds the Android app: exports from a copy of the project whose big files are written plain, packs those files as a whole, aligns and signs.
   python3 tools/apk.py [out/saltline.apk]      needs: godot on the path, JAVA_HOME, and the SDK and keystore that Godot's editor settings name"""
import os, sys, shutil, subprocess, zipfile, zlib, struct, glob, re, time
from multiprocessing import Pool
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); GAME = ROOT + '/game'; TMP = ROOT + '/build/apk'; OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else ROOT + '/out/saltline.apk'; t0 = time.time()
def say(*a): print('%6.1f s ' % (time.time() - t0), *a, flush=True)
def run(c, **k):
    r = subprocess.run(c, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, **k)
    if r.returncode: print(r.stdout[-3000:]); sys.exit('failed: ' + ' '.join(c[:4]))
    return r.stdout
def setting(n, d=''): m = re.search(r'export/android/%s = "([^"]*)"' % n, open(sorted(glob.glob(os.path.expanduser('~/.config/godot/editor_settings-4*.tres')))[-1]).read()); return m.group(1) if m else d
PACK = ('.res', '.ctex')
def squeeze(a):
    apk, n = a; d = zipfile.ZipFile(apk).read(n); c = zlib.compressobj(9, zlib.DEFLATED, -15, 9); b = c.compress(d) + c.flush(); return n, zlib.crc32(d), len(d), b
if __name__ == '__main__':
    shutil.rmtree(TMP, ignore_errors=True); os.makedirs(TMP); subprocess.run(['cp', '-al', GAME, TMP + '/game'], check=True)
    L = [os.path.relpath(p, GAME) for p in glob.glob(GAME + '/**/*.res', recursive=True) if not p.startswith((GAME + '/dev', GAME + '/android')) and open(p, 'rb').read(4) == b'RSCC']; open(TMP + '/list.txt', 'w').write('\n'.join(sorted(L)))
    print(run(['godot', '--headless', '--path', GAME, '-s', 'dev/unpack.gd', '--', TMP + '/list.txt', TMP + '/plain']).strip().split('\n')[-1])
    for p in L: q = TMP + '/game/' + p; os.remove(q); os.rename(TMP + '/plain/' + p, q)          # the copy shares its files with the project: take the link away first
    say('plain files ready'); raw = TMP + '/raw.apk'; run(['godot', '--headless', '--path', TMP + '/game', '--export-debug', 'Android', raw]); say('exported', os.path.getsize(raw) >> 20, 'MiB')
    Z = zipfile.ZipFile(raw); N = [i.filename for i in Z.infolist() if i.filename.startswith('assets/') and i.filename.endswith(PACK) and i.compress_type == 0 and i.file_size > 2000]
    with Pool(4) as pool: Q = {n: q for n, *q in pool.imap_unordered(squeeze, [(raw, n) for n in N], chunksize=8)}
    say('packed', len(Q), 'files'); un = TMP + '/unsigned.apk'
    with open(un, 'wb') as f:                                                              # a plain zip writer: entries that are not touched are copied as they are
        cd = []
        with open(raw, 'rb') as src:
            for i in Z.infolist():
                if i.filename.startswith('META-INF/') and i.filename.endswith(('.SF', '.RSA', '.MF', '.DSA', '.EC')): continue
                nm = i.filename.encode(); q = Q.get(i.filename)
                if q and len(q[2]) < i.file_size * 0.97: crc, size, data, m = q[0], q[1], q[2], 8
                else: src.seek(i.header_offset); h = src.read(30); src.seek(i.header_offset + 30 + struct.unpack('<HH', h[26:30])[0] + struct.unpack('<HH', h[26:30])[1]); data = src.read(i.compress_size); crc, size, m = i.CRC, i.file_size, i.compress_type
                off = f.tell(); f.write(struct.pack('<4sHHHHHIIIHH', b'PK\3\4', 20, 0, m, 0, 0x5A21, crc, len(data), size, len(nm), 0) + nm); f.write(data); cd.append(struct.pack('<4sHHHHHHIIIHHHHHII', b'PK\1\2', 20, 20, 0, m, 0, 0x5A21, crc, len(data), size, len(nm), 0, 0, 0, 0, 0, off) + nm)
        o = f.tell(); [f.write(c) for c in cd]; f.write(struct.pack('<4sHHHHIIH', b'PK\5\6', 0, 0, len(cd), len(cd), f.tell() - o, o, 0))
    BT = sorted(glob.glob(setting('android_sdk_path') + '/build-tools/*'))[-1]; run([BT + '/zipalign', '-f', '4', un, TMP + '/aligned.apk']); os.makedirs(os.path.dirname(OUT), exist_ok=True)
    run([BT + '/apksigner', 'sign', '--ks', setting('debug_keystore'), '--ks-key-alias', setting('debug_keystore_user', 'androiddebugkey'), '--ks-pass', 'pass:' + setting('debug_keystore_pass', 'android'), '--out', OUT, TMP + '/aligned.apk']); run([BT + '/apksigner', 'verify', OUT]); run([BT + '/zipalign', '-c', '4', OUT])
    say('signed', OUT, round(os.path.getsize(OUT) / 2 ** 20, 1), 'MiB'); shutil.rmtree(TMP)
