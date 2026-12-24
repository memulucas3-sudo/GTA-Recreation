class_name CellData extends Resource
## One 192 m streaming cell: close-up geometry, collision and prop placement.
@export var mesh: ArrayMesh
@export var trims: Array[ArrayMesh] = []           # built detail in four quarters of 96 m, each with its own distance levels and a lighter shadow shape
@export var room: ArrayMesh                        # lamplit interior, drawn only from close by
@export var faces: Array[PackedVector3Array] = []   # four quadrants, so each can be added in its own frame
@export var kinds := PackedStringArray()
@export var bufs: Array[PackedFloat32Array] = []   # MultiMesh buffers in world space: 12 transform + 4 custom floats per prop, sorted by tile
@export var tiles: Array[PackedInt32Array] = []    # per kind: [24 m tile, first, last+1] triplets
