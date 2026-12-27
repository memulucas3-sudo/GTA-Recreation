"""Writes .import files for the plain 2D textures so they are GPU-compressed with mipmaps on phones."""
import os, sys
O = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'game', 'art', 'tex'))
T = '''[remap]

importer="texture"
type="CompressedTexture2D"

[deps]

source_file="res://art/tex/%s.png"

[params]

compress/mode=%d
compress/high_quality=%s
compress/lossy_quality=0.85
compress/hdr_compression=0
compress/normal_map=2
compress/channel_pack=0
mipmaps/generate=%s
mipmaps/limit=-1
roughness/mode=0
roughness/src_normal=""
process/fix_alpha_border=%s
process/premult_alpha=false
process/normal_map_invert_y=false
process/hdr_as_srgb=false
process/hdr_clamp_exposure=false
process/size_limit=0
detect_3d/compress_to=0
'''
# name: (mode 0 lossless / 2 vram, high quality, mips, fix alpha border)
S = dict(clouds=(0, 0, 1, 0), rooms=(2, 1, 1, 0), signs=(2, 1, 1, 0), marks=(2, 1, 1, 0), chainlink=(2, 1, 1, 0), noise=(2, 1, 1, 0), lamp=(2, 1, 1, 0), sat=(2, 0, 1, 0), tall=(2, 0, 1, 0), tall2=(2, 0, 1, 0), map=(2, 1, 1, 0), grass=(2, 1, 0, 0), leaf_a=(2, 1, 1, 0), leaf_b=(2, 1, 1, 0), tree_a=(2, 1, 1, 0), tree_b=(2, 1, 1, 0), shore=(0, 0, 0, 0), street_env=(2, 1, 1, 0), street_envn=(2, 1, 1, 0), fx=(2, 1, 1, 0), fxd=(2, 1, 1, 0), drift=(2, 1, 1, 0), lamp2=(2, 1, 1, 0), sat2=(2, 0, 1, 0), map2=(2, 1, 1, 0), grass2=(2, 1, 0, 0), shore2=(0, 0, 0, 0), grime=(2, 1, 1, 0), goods=(2, 1, 1, 0))
b = lambda v: 'true' if v else 'false'
def hero():
    """sheets of the leading characters (art/hero): the best packing, fine weaves as an array of eight"""
    import glob
    for f in glob.glob(O.replace('art/tex', 'art/hero') + '/*.png'):
        n = os.path.basename(f)[:-4]; t = (T % (n, 2, 'true', 'true', 'false')).replace('res://art/tex/', 'res://art/hero/')
        if n == 'fabric': t = t.replace('importer="texture"', 'importer="2d_array_texture"').replace('CompressedTexture2D"', 'CompressedTexture2DArray"').replace('mipmaps/limit=-1', 'mipmaps/limit=-1\nslices/horizontal=1\nslices/vertical=8')
        old = open(f + '.import').read() if os.path.exists(f + '.import') else ''
        if 'high_quality=true' not in old: open(f + '.import', 'w').write(t)
if __name__ == '__main__':
    hero()
    for n, (m, h, mi, fx) in S.items():
        if (len(sys.argv) == 1 or n in sys.argv[1:]) and os.path.exists(f'{O}/{n}.png'): open(f'{O}/{n}.png.import', 'w').write(T % (n, m, b(h), b(mi), b(fx)))
