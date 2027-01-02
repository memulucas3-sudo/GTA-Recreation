class_name Moves
## Recorded human movement and the native core that plays it (native/motion.cpp). `core` stays null where the library cannot be loaded:
## the figures then fall back to the plain animation player.
static var core: Object
## numbers of the core's settings (native/motion.h) and the kinds of movement (tools/art/motionpack.py)
enum {TWIST, IK, KICK, KICKUP, SLUMP, LEAN, TALK, LOCKS, LIFE, LHAND, BANK, PITCH, RATE, ACC, DIP, SWAY, NARROW, CHEST, HEAD, SHOULD, SWING, ABD, ELBOW, RHAND, FINE}
const MEN := 1; const WOMEN := 2; const OLD := 4; const DRUNK := 8; const HURT := 16; const CROUCH := 32; const SNEAK := 64; const GUARD := 128; const SIDE := 256; const CASUAL := 512; const CARRY := 1024; const PHONE := 2048; const GUT := 8192; const HE := 16384
static var id := {}                      # clip name -> number in the library
static var list: Array = []
static var tried := false
static var palm := {}                    # name of a finger pose (tools/art/handpose.py) -> its number for LHAND and RHAND
static var bones := {}                   # finger joints and twist bones behind the 33 of the recordings
static func setup() -> bool:
	if tried: return core != null
	tried = true; bones = JSON.parse_string(FileAccess.get_file_as_string("res://art/people/bones.json")); for i in bones.hands.size(): palm[bones.hands[i]] = i + 1
	if OS.get_environment("SALT_PLAIN") != "" or preload("res://core/guard.gd").careful or not ClassDB.class_exists("Motion"): push_warning("motion library missing: using plain clips"); return false
	var b := FileAccess.get_file_as_bytes("res://art/people/motion.bin"); var n := b.size()
	if n < 100 or b.slice(n - 4).get_string_from_ascii() != "MOVJ": return false
	var j := b.decode_u32(n - 8); var h: Variant = JSON.parse_string(b.slice(n - 8 - j, n - 8).get_string_from_utf8())
	if not h is Dictionary: return false
	var c: Object = ClassDB.instantiate("Motion")
	if c == null or int(c.load_moves(b, n)) == 0: push_warning("motion library could not be read"); return false
	list = h.clips
	for i in list.size(): id[list[i].name] = i
	c.hands(PackedFloat32Array(bones.q).to_byte_array(), bones.hands.size()); core = c; return true
