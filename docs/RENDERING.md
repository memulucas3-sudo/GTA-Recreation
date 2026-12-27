# How the picture is made

Saltline runs on **Godot 4.7** with its **Mobile renderer** (Vulkan, forward, one pass per tile), and falls back to the engine's OpenGL ES 3 renderer on phones without usable Vulkan. Everything below was chosen for that renderer. It has no screen-space ambient occlusion, no screen-space reflections, no volumetric fog, no temporal antialiasing, no subsurface scattering and no automatic exposure, so the game does not ask for them; where the look needs such an effect, it is baked or calculated in a cheaper way.

## Light

- **One sun or moon with a real shadow map** (two cascades from High upwards), and a sky light with a separate colour from above and from the horizon. Sun, sky, exposure and haze follow one table by the hour of the day and by the weather.
- **One shared light function** for every material (`game/shaders/sunlight.gdshaderinc`): diffuse plus a GGX highlight. It averages the soft shadow over 2 x 2 pixels, which removes the dot pattern of the engine's filter without another texture read. Every material states how much it mirrors, so grass, brick, glass and wet asphalt answer the sun differently.
- **Cloud shadows** drift over the land, computed per vertex.
- **Street lamps** are not lights in the engine. Their light is calculated once into a map of the whole county, including the shade of the houses, and read by every surface. That is what makes hundreds of lamps possible.
- **Moving lights** (muzzle flashes, fires, headlamps, sirens) are a handful of shader parameters shared by all materials.
- **Shops** are baked: lamp light and daylight per vertex, with a small light box for the people inside.
- **Exposure** adapts like an eye. A script samples how much of what the camera sees lies in the shade and eases the exposure towards it.

## Materials

- Colour, relief, roughness and ambient occlusion for every surface, from photographs. Colour is stored as a ratio to the surface's own average, so one brick texture can be tinted without looking painted.
- **Near ground takes its colour from the map of the land and its structure from photographs.** Near and far ground therefore match, and no tile repeats visibly.
- **Reflections**: cars, glass and shop windows mirror a photographed street panorama. Wet asphalt mirrors the real outline of the houses: the shader walks six steps along the mirrored ray through a small height map of the city, so the gap of sky runs down the middle of the street and the house fronts lie on both sides.
- **People**: skin has its own light function (soft wrap per colour channel, two highlight layers, thin ears and nostrils), cloth has its weave near the camera, hair is painted hair by hair and shaded along its direction. Up to 40 people share two texture arrays.

## Detail and distance

- Three to four levels for everything that has a mesh; the world switches by the size on the screen, not by metres.
- Everything that repeats (props, trees, grass, litter, rain, particles) is drawn as instances.
- Houses occlude what stands behind them (software occlusion on the processor), and materials are drawn from near to far so that hidden pixels are never shaded.
- Near trees and people cast their shadow with a simpler mesh than the one you see.
- Leaves and grass keep the same coverage in every mip level, so crowns do not thin out with distance.
- The interface is drawn once into its own picture and redrawn only when something on it changes: 11 draw calls instead of about 97.

## Texture memory

ASTC throughout: 4 x 4 blocks for walls and ground, 8 x 8 for people and cars, high-quality blocks for the data maps.

## Settings

| | Low | Medium | High | Ultra |
|---|---|---|---|---|
| Shadow map | 1024, hard | 2048, soft | 2048, softer | 4096, softest |
| Shadow distance | 40 m | 58 m | 100 m | 130 m |
| Antialiasing (MSAA) | off | 2 x | 2 x | 4 x |
| Grass clumps | 520 | 1,300 | 2,700 | 4,300 |
| City around you | 130 m | 165 m | 200 m | 230 m |
| People and traffic | 65 / 70 % | 85 % | 100 % | 115 % |

Sharpness (the resolution of the 3D picture) is separate, from 50 to 100 %.

## Holding the frame rate

`game/core/pace.gd` compares how long the graphics chip and the processor need with what 60 pictures a second allow. It gives up things in this order: an extra quality step it had added itself, sharpness down to about 56 %, some of the crowd if the processor is the bottleneck, then an even 30 pictures a second with the sharpness raised again, and only after that a lower quality level. It goes back up when there is room, but not to a level that has just proved too much. What it finds is remembered for the next start.

Android's thermal state is not available to the engine, so a phone that gets hot shows up as longer frame times and is treated the same way.

## Movement

People are not animated by a set of loops. A small C++ library (`native/motion.cpp`) holds 430 recorded clips, about 79,000 poses, and looks eight times a second for the recorded moment that best continues the current movement in the wished direction. Feet that stand are locked to the ground, legs are solved down to kerbs and steps, and changes between clips keep the momentum of every joint. Faces, eyes, fingers, breathing, flinches and grips on weapons are laid over that. The library needs roughly 10 to 25 microseconds per person and step on a desktop processor.

## What was measured, and what was not

Draw calls, triangles and processor time were measured during development with the game running on a desktop with a software renderer: roughly 100 to 160 draw calls and 350,000 to 500,000 triangles in the towns at Medium. The shaders were compiled with the open-source driver for Adreno chips to compare their cost. Frame rates on real phones can only come from real phones: the performance test in the settings produces a report for exactly that.
