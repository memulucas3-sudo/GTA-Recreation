class_name County extends Resource
## The land round Port Maren: heights every 6 m over 6144 x 6144 m. The game grows the ground of a cell from it when somebody comes near.
const X0 := -1536.0
const Z0 := -4608.0
const N := 1025
const S := 6.0
@export var h := PackedFloat32Array()      # height of the land at every corner
@export var low := PackedByteArray()       # how many centimetres the bare earth lies below it (deep under the towns, where paving takes its place)
@export var w := PackedByteArray()         # four a corner: grass, dry grass, rock, sand
@export var dry := PackedByteArray()       # 255 = desert
@export var land := PackedByteArray()      # 32 x 32 cells: 1 = there is land
const DEEP := 60
static func outside(x: float, z: float) -> bool: return x < -1536.0 or x > 1536.0 or z < -1536.0 or z > 1536.0
func has(c: Vector2i) -> bool: return c.x >= 0 and c.x < 32 and c.y >= -16 and c.y < 16 and (c.x > 15 or c.y < 0) and land[c.x + 32 * (c.y + 16)] > 0
## The ground is flat within every triangle; the diagonal runs from the north-west to the south-east corner of each square
func height(x: float, z: float) -> float:
	var u := clampf((x - X0) / S, 0.0, N - 1.001); var v := clampf((z - Z0) / S, 0.0, N - 1.001); var i := int(u); var j := int(v); var fx := u - i; var fz := v - j; var k := j * N + i; var a := h[k]; var d := h[k + N + 1]
	if fx > fz: var b := h[k + 1]; return a + (b - a) * fx + (d - b) * fz
	var c := h[k + N]; return a + (c - a) * fz + (d - c) * fx
## Surface arrays and collision of one cell; runs on a worker thread
func grow(c: Vector2i) -> Array:
	var i0 := c.x * 32; var j0 := (c.y + 16) * 32; var P := PackedVector3Array(); var NN := PackedVector3Array(); var C := PackedColorArray(); var U := PackedVector2Array(); P.resize(1089); NN.resize(1089); C.resize(1089); U.resize(1089); var I := PackedInt32Array(); I.resize(6144); var F: Array[PackedVector3Array] = [PackedVector3Array(), PackedVector3Array(), PackedVector3Array(), PackedVector3Array()]; var q := 0; var m := N - 1
	for j in 33:
		for i in 33:
			var gi := i0 + i; var gj := j0 + j; var k := gj * N + gi; var l := k - (1 if gi > 0 else 0); var r := k + (1 if gi < m else 0); var t := k - (N if gj > 0 else 0); var b := k + (N if gj < m else 0)
			P[q] = Vector3(i * S - 96.0, h[k] - low[k] * 0.01, j * S - 96.0); NN[q] = Vector3(h[l] - h[r], 12.0, h[t] - h[b]).normalized(); C[q] = Color8(w[k * 4], w[k * 4 + 1], w[k * 4 + 2], w[k * 4 + 3]); U[q] = Vector2(dry[k] / 255.0, 0.0); q += 1
	q = 0
	for j in 32:
		for i in 32:
			var a := j * 33 + i; I[q] = a; I[q + 1] = a + 1; I[q + 2] = a + 34; I[q + 3] = a; I[q + 4] = a + 34; I[q + 5] = a + 33; q += 6
			var k := (j0 + j) * N + i0 + i
			if low[k] >= DEEP and low[k + 1] >= DEEP and low[k + N] >= DEEP and low[k + N + 1] >= DEEP: continue
			if maxf(maxf(P[a].y, P[a + 1].y), maxf(P[a + 33].y, P[a + 34].y)) < -7.0: continue
			F[(1 if i > 15 else 0) + (2 if j > 15 else 0)].append_array([P[a], P[a + 1], P[a + 34], P[a], P[a + 34], P[a + 33]])
	var A := []; A.resize(Mesh.ARRAY_MAX); A[Mesh.ARRAY_VERTEX] = P; A[Mesh.ARRAY_NORMAL] = NN; A[Mesh.ARRAY_COLOR] = C; A[Mesh.ARRAY_TEX_UV2] = U; A[Mesh.ARRAY_TEX_UV] = U; A[Mesh.ARRAY_INDEX] = I; return [A, F]
