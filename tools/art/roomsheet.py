"""build/rooms/pics/NN.png (taken in the engine by dev/roompics.gd) -> game/art/tex/rooms.png, 4 x 5 pictures of 512"""
import os; from PIL import Image
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); S = Image.new('RGB', (2048, 2560))
for i in range(20): S.paste(Image.open(f'{B}/build/rooms/pics/{i:02d}.png').convert('RGB').resize((512, 512)), ((i % 4) * 512, (i // 4) * 512))
S.save(f'{B}/game/art/tex/rooms.png'); print(S.size)
