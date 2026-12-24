class_name FarData extends Resource
## Always-resident skyline: facades, roofs and coarse ground for every cell.
@export var cells: Array[Vector2i] = []
@export var base: Array[ArrayMesh] = []
@export var ground: Array[ArrayMesh] = []
@export var trees: Array[PackedFloat32Array] = []
@export var lamps: PackedFloat32Array = []      # x, y, z of the lens and its height above the street, for every lamp in the city
