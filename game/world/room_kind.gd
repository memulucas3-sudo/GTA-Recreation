class_name RoomKind extends Resource
## A furnished room behind a shop front, or (names front_*) the front itself. Made by dev/import_rooms.gd from build/rooms.
@export var mesh: ArrayMesh        # the room from close by; for a front: frames, sills and reveals
@export var low: ArrayMesh         # the same room with a fraction of the triangles; for a front: everything with the door shut
@export var glass: ArrayMesh       # panes of cases and fridges; for a front: the shop window
@export var door: ArrayMesh        # fronts only: the leaf, hinged at its own origin
@export var door_glass: ArrayMesh
@export var glass_low: ArrayMesh   # fronts only: all panes with the door shut
@export var meta := {}             # h, solid, sit, look, keeper, desk, rack, light ... or hinge, door, win, w, h
