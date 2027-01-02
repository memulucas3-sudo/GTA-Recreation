// SALTLINE motion core: plays recorded human movement on a skeleton.
// Plain C interface, no C library needed: the same file runs in the engine extension, on the phone and in the Python test bench.
#pragma once
#include <stdint.h>
#include <stddef.h>
#ifdef __cplusplus
extern "C" {
#endif
#define MO_API __attribute__((visibility("default")))
enum { MO_BONES = 33, MO_ACTORS = 256 };
// ---- library of clips
MO_API int   mo_load(const uint8_t *data, int size);                         // 1 = fine
MO_API int   mo_clips(void);
MO_API int   mo_rows(void);                                                   // searchable moments
// ---- people
MO_API int   mo_new(int female);
MO_API void  mo_free(int a);
MO_API void  mo_sex(int a, int female);
MO_API void  mo_play(int a, int clip, float fade, float pace, int restart);   // one clip, any change is taken over with its momentum
MO_API float mo_cue(int a, int clip, float t0, float t1, int mirror, float fade, float pace);     // a clip from the moment between t0 and t1 that fits the present pose best; mirror -1 = whichever side fits. Returns that moment
MO_API void  mo_pace(int a, float pace);
MO_API void  mo_seek(int a, float t);
MO_API float mo_time(int a);
MO_API float mo_length(int clip);
MO_API int   mo_clip(int a);
MO_API int   mo_done(int a);
MO_API void  mo_match(int a, uint32_t mask, float fade);                      // free movement: the best recorded moment is searched all the time
MO_API int   mo_mode(int a);                                                  // 0 clip, 1 free movement
MO_API void  mo_drive(int a, float dt, float gx, float gz, float gyaw, float hmove, float hturn);   // wished velocity and facing -> smooth body movement; hmove/hturn 0 = by itself
MO_API void  mo_get_drive(int a, float *out);                                 // vx, vz, yaw, turning speed
MO_API void  mo_state(int a, float vx, float vz, float yaw);                  // what became of it after collisions
MO_API void  mo_body(int a, float x, float y, float z, float yaw, float vx, float vz);              // where the body is in the picture that is about to be drawn
MO_API void  mo_way(int clip, float t, float *out);                           // how far a clip has carried the person after t seconds: x, z, yaw
MO_API void  mo_feet(int a, float w, float hl, float hr, const float *nl, const float *nr);         // ground under the feet relative to the body; w = how much it counts
MO_API void  mo_step(int a, float dt);
MO_API const float *mo_pose(int a);                                           // 33 local rotations (x y z w), hip position, offset of the figure from the body (x, z, yaw)
// ---- on top of the legs
MO_API void  mo_up_play(int a, int clip, float fade, int lock, float pace, int restart);
MO_API void  mo_up_pose(int a, int clip, float x, float fade, int lock);
MO_API void  mo_up_stop(int a, float fade);
MO_API float mo_up_get(int a, int what);                                      // 0 weight, 1 wish, 2 clip, 3 time, 4 done
MO_API void  mo_up_set(int a, int what, float v);                             // 0 weight, 3 time, 5 pace
MO_API void  mo_set(int a, int what, float v);                                // MO_LEAN ...
MO_API void  mo_gaze(int a, int on, float x, float y, float z);               // point in the world
MO_API void  mo_grip(int a, const float *m12);                                // left wrist relative to the right hand: basis columns, origin
MO_API void  mo_jolt(int a, float x, float z, float k, int low);
MO_API void  mo_settle(int a, float *o3);                                     // place and heading become those of the hips; what is visible stays where it is (after getting up). o3 = x, z, heading
MO_API void  mo_rebase(int a, float dx, float dy, float dz);                  // the body has been set down elsewhere, what is visible stays where it is (after climbing)
MO_API void  mo_grab(int a, const float *pose);                               // take over a pose from outside: 33 rotations, hip position in the figure's space
enum { MO_TWIST, MO_IK, MO_KICK, MO_KICKUP, MO_SLUMP, MO_LEAN, MO_TALK, MO_LOCKS, MO_LIFE, MO_LHAND, MO_BANK, MO_PITCH, MO_RATE, MO_ACC, MO_DIP, MO_SWAY, MO_NARROW, MO_CHEST, MO_HEAD, MO_SHOULD, MO_SWING, MO_ABD, MO_ELBOW, MO_RHAND, MO_FINE, MO_PARAMS };
MO_API void  mo_hands(const float *q, int poses);                             // finger poses of the left hand, 15 rotations each
MO_API const float *mo_extra(int a);                                          // 28 more rotations (twist of the arms, finger joints) behind the 33, 0 = not wanted now
MO_API int   mo_info(int a, float *out);                                      // for tests: matched row, cost, contacts ...
#ifdef __cplusplus
}
#endif
