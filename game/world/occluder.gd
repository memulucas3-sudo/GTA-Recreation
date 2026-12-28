extends RefCounted
## The engine's ray library reads four bytes behind the last corner of an occluder: the engine adds a spare corner against that, but then counts it as a real one.
## Android puts a guard page behind every large block of memory, so the game was closed on the first picture whenever the corners (12 bytes each) filled the
## block (steps of 16 bytes) exactly - that was the crash of 0.6.0. Two corners more than a multiple of four always leave twelve bytes of room.
static func roomy(o: ArrayOccluder3D) -> ArrayOccluder3D:
	var v := o.get_vertices(); if v.is_empty() or v.size() % 4 == 2: return o
	while v.size() % 4 != 2: v.append(v[v.size() - 1])
	o.set_arrays(v, o.get_indices()); return o
