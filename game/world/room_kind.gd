class_name RoomKind extends Resource
## A furnished room behind a shop front, or (names front_*) the front itself. Made by dev/import_rooms.gd from build/rooms.
@export var mesh: ArrayMesh        # the room from close by; for a front: frames, sills and reveals
@export var low: ArrayMesh         # the same room with a fraction of the triangles; for a front: everything with the door shut
@export var glass: ArrayMesh       # panes of cases and fridges; for a front: the shop window
@export var door: ArrayMesh        # fronts only: the leaf, hinged at its own origin
@export var door_glass: ArrayMesh
@export var glass_low: ArrayMesh   # fronts only: all panes with the door shut
@export var meta := {}             # h, solid, sit, look, keeper, desk, rack, light ... or hinge, door, win, w, h

const WAY := [[1.98, 3.02, 2.30, 0.75], [0.38, 1.33, 2.46, 0.30], [3.58, 4.62, 2.35, 0.30], [1.62, 2.50, 2.48, 0.30]]      # the way in, measured in a room 5 m wide: from, to, height, depth of the reveal
const STYLE := ["glass", "wood", "steel", "lobby"]
## Which of the 25 x 46 squares of 20 cm nobody can stand on (1 = furniture or wall), row by row from the pavement inwards. dev/nets.gd writes them all into art/rooms/nets.bin
static func squares(M: Dictionary) -> PackedByteArray:
	var w: Array = WAY[STYLE.find(M.style)]; var out := PackedByteArray(); out.resize(25 * 46)
	for x in 25:
		for y in range(-7, 39):
			var p := Vector2(x + 0.5, y + 0.5) * 0.2; var ok := p.x > 0.40 and p.x < 4.60 and p.y > 0.58 and p.y < 7.55
			if p.y <= maxf(float(w[3]), 0.30) + 0.30: ok = p.x > float(w[0]) + 0.22 and p.x < float(w[1]) - 0.22 or p.y < -0.35
			if ok:
				for b: Array in M.solid:
					if b[2] > 1.7 or b[5] - b[2] < 0.05: continue
					if Vector2(maxf(maxf(b[0] - p.x, p.x - b[3]), 0.0), maxf(maxf(b[1] - p.y, p.y - b[4]), 0.0)).length() < 0.27: ok = false; break
			out[(y + 7) * 25 + x] = 0 if ok else 1
	return out
