class_name CityGraph extends Resource
## Lanes, junction turns, pavements and named places, with spatial lookups.
@export var lane_pts := PackedVector3Array()
@export var lane_off := PackedInt32Array()
@export var lane_info := PackedInt32Array()       # 8 per lane: edge, index, count, to-node, from-node, class, name, speed*10
@export var next_off := PackedInt32Array()
@export var nexts := PackedInt32Array()           # 3 per link: lane, kind (0 straight 1 right 2 left 3 u-turn), turn
@export var turn_pts := PackedVector3Array()
@export var turn_off := PackedInt32Array()
@export var node := PackedVector3Array()          # x, z, signal offset or -1
@export var names := PackedStringArray()
@export var walk := PackedVector3Array()
@export var walk_e := PackedFloat32Array()        # 4 per edge: a, b, crossing flag, signal code or -1
@export var walk_w := PackedFloat32Array()        # 2 per edge: free width to the one side and the other (against and along UP x direction), from dev/walkroom.gd
@export var places := {}
@export var height := PackedFloat32Array()        # 1025 x 1025, 3 m spacing
