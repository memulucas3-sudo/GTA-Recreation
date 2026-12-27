# SALTLINE

An original open-world crime game for Android, set in the invented **Maren County**: the harbour city of **Port Maren**, the old cathedral city of **Aldermoor**, the neon desert town of **Cinder Wells**, and the villages, farms, woods and highways between them. You play Jude or Wren Calloway, home after three years to a towing garage that is one missed payment away from belonging to the harbour boss.

The county, its streets and shops, the people, cars, weapons, story, radio stations and music were made for this game. Surfaces, plants and rocks start from photographs and scans, movements from motion recordings, and many sound effects from recordings that their authors gave to the public; the credits name them. It uses no characters, maps, names, art or code from any other game.

![Port Maren](docs/1.jpg)

| | |
|---|---|
| ![Ember Boulevard, Cinder Wells](docs/2.jpg) | ![The market in Aldermoor](docs/3.jpg) |
| ![Rain in Port Maren](docs/4.jpg) | ![Jude](docs/5.jpg) |

## Install

1. Download the APK from the [latest release](../../releases/latest) on an Android phone (Android 7 or newer, 64-bit).
2. Open the file. Android asks once whether your browser may install apps; allow it.
3. The first start takes a little longer while the phone prepares the graphics.

The game needs no network connection and collects nothing.

## What is in it

- One continuous world, about 6 by 6 kilometres with some 33 square kilometres of land: three cities, a fishing village, a highway strip, a hamlet, eight farms, a harbour, a beach and pier, an airfield, a desert with oil pumps, woods, moors and hill roads
- A story of nine voiced missions with two endings, plus towing, taxi and delivery work, four street races, street events and thirty hidden glass floats
- Seventeen kinds of vehicle with doors, bonnets, dents, breaking glass, tyres that burst, engine fires and explosions
- More than 4,000 shops, bars, cafes, offices and flats that you can walk into, with people working and shopping in them
- People who walk, talk, phone, smoke, drink coffee, put up umbrellas in the rain, run, call the police and answer when you speak to them
- Police with five levels, a gang that comes after you, twelve weapons, cover, stealth and hand-to-hand fighting
- Money that matters: shops, clothes, food, homes, businesses, goods to trade between five posts, news that moves prices, loans, and the health card that pays your hospital bill
- Day and night, and weather that differs by region: fair, overcast, rain, thunderstorms, morning mist, desert dust
- Five radio stations, photo mode, autosave and three save slots

## Controls

Touch: left thumb moves, right thumb looks. The buttons change with what you are doing, and the round button on the right always says what it will do. Size, position, transparency, left-handed layout, tilt or button steering and look speed are in Settings. Game controllers and keyboards work too.

## Graphics settings

Low, Medium, High and Ultra, with the sharpness (resolution) separate. With *Adjust sharpness by itself* switched on, as it is on a phone from the start, the game measures itself while you play: it holds 60 pictures a second by lowering the sharpness first, and settles for an even 30 when 60 is out of reach.

*Settings > Graphics > Performance test* drives a fixed route of about four minutes and writes a report you can copy. That report is the most useful thing to attach to an issue about speed.

How the picture is made, and why, is described in [`docs/RENDERING.md`](docs/RENDERING.md).

## Build it yourself

The game runs on Godot 4.7 (Mobile renderer). `game/` is the Godot project; open it, let it import, and export with the Android preset. `tools/` holds the Python programs that build the county, the vehicles, the people, the textures and the sounds from scratch, `native/` the C++ library that animates the people:

```
native/build.sh                              # the motion library, for Linux and Android
python3 tools/world/city.py                  # the county -> build/world
godot --headless --path game -s dev/import_world.gd
godot --headless --path game -s dev/import_graph.gd
```

`tools/art` makes the models, textures and animations (Blender as a Python module), `tools/audio` the voices, music and effects.

## Credits and licences

See [`game/CREDITS.txt`](game/CREDITS.txt).
