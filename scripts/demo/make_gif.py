"""record.cjs가 찍은 1000×625 프레임을 800×500 GIF로 묶는다 (Pillow 필요).

    python3 make_gif.py <frames_dir> <out.gif>

팔레트는 모든 프레임을 합친 이미지에서 한 번 뽑아 모든 프레임에 같이 쓴다.
"""
import json
import sys
from pathlib import Path

from PIL import Image

frames_dir, out = Path(sys.argv[1]), Path(sys.argv[2])
durations = json.loads((frames_dir / "durations.json").read_text())
files = sorted(frames_dir.glob("[0-9][0-9][0-9].png"))
assert len(files) == len(durations), (len(files), len(durations))

W, H = 800, 500
frames = [Image.open(f).convert("RGB").resize((W, H), Image.LANCZOS) for f in files]
sheet = Image.new("RGB", (W, H * len(frames)))
for i, im in enumerate(frames):
    sheet.paste(im, (0, H * i))
palette = sheet.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
frames = [im.quantize(palette=palette, dither=Image.Dither.NONE) for im in frames]
frames[0].save(out, save_all=True, append_images=frames[1:], duration=durations, loop=0, disposal=1)
print(f"{out}: {len(frames)} frames, {sum(durations) / 1000:.2f} s, {out.stat().st_size / 1024:.0f} KB")
