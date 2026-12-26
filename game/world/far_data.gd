class_name FarData extends Resource
## Always-resident skyline: facades, roofs and coarse ground for every cell.
@export var cells: Array[Vector2i] = []
@export var base: Array[ArrayMesh] = []
@export var ground: Array[ArrayMesh] = []
@export var trees: Array[PackedFloat32Array] = []
@export var lamps: PackedFloat32Array = []      # x, y, z of the lens and its height above the street, for every lamp in the city
@export var holes: Array[PackedByteArray] = []   # per cell: the packed corners of every painted shop front that gives way to a real one, 32 bytes a quad, in the order of places.shops
@export var groups: Array[Vector2i] = []        # ground of the wider county in squares of 4 x 4 cells
@export var group_mesh: Array[ArrayMesh] = []   # UV2.x = number of the cell a corner belongs to, so that cells drawn from close by can be left out
