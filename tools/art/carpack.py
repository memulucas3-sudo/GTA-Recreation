"""Packs the per-vehicle overlay and detail sheets into two layered textures and notes who uses which layer."""
import os, json, subprocess
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); D = R + '/build/cars/'
A = ['corvane', 'taxi', 'police', 'pipkin', 'vantro', 'serrano', 'highmoor', 'drover', 'towline', 'haulette', 'ambulance', 'brawler', 'bus', 'hauler', 'courier', 'pell']
B = ['corvane', 'pipkin', 'vantro', 'serrano', 'highmoor', 'drover', 'haulette', 'brawler', 'bus', 'hauler']; SH = dict(taxi='corvane', police='corvane', kestrel='corvane', towline='drover', ambulance='haulette', courier='haulette', pell='hauler')
# a quarter of the size of the ordinary format and, on these sheets, no difference to be seen (46 to 50 dB)
J_ = [dict(out=f'res://art/cars/car_{q}.ctexarray', size=1024, block=8, srgb=int(q == 'a'), files=[f'{D}{n}_{q}.png' for n in L_]) for q, L_ in (('a', A), ('b', B))]; json.dump(J_, open(D + 'atlas.json', 'w'))
print(subprocess.run(['godot', '--headless', '--path', R + '/game', '-s', 'dev/pack_array.gd', '--', D + 'atlas.json'], capture_output=True, text=True, timeout=900).stdout[-300:])
json.dump({n: [A.index(n) if n in A else 0, B.index(SH.get(n, n))] for n in A + ['kestrel']}, open(D + 'layers.json', 'w')); print('packed', len(A), len(B))
