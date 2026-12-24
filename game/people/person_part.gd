class_name PersonPart extends Resource
## One body part (head, hair, top, legs, shoes, hat): raw arrays per detail level, joined into whole people by PeopleLib.
@export var lods: Array = []      # each {surface: Array(Mesh.ARRAY_MAX)}
@export var meta := {}
@export var layer := 0
