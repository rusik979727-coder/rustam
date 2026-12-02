"""Эффект қабаттарын (PNG) жасайды: қызыл жарқыл, қараңғы виньетка, алтын сәуле, финал фоны."""
import sys
import numpy as np
from PIL import Image

OUT = sys.argv[1]
W, H = 1080, 1920
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)


def radial(cx, cy, rx, ry):
    return np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)


def save(rgb, alpha, name):
    a = np.clip(alpha, 0, 1)
    img = np.zeros((H, W, 4), np.uint8)
    img[..., :3] = rgb
    img[..., 3] = (a * 255).astype(np.uint8)
    Image.fromarray(img, "RGBA").save(f"{OUT}/{name}")


# Қызыл жиек (ауырсыну): ортасы мөлдір, шеті қызыл
d = radial(W / 2, H * 0.55, W * 0.62, H * 0.55)
save((200, 10, 20), np.clip((d - 0.55) / 0.6, 0, 1) ** 1.3 * 0.95, "red_vig.png")

# Қараңғы виньетка (қорқыныш)
d = radial(W / 2, H * 0.42, W * 0.55, H * 0.45)
save((0, 0, 0), np.clip((d - 0.35) / 0.7, 0, 1) ** 1.1 * 0.97, "dark_vig.png")

# Алтын сәуле (үміт): жоғарғы оң жақтан түсетін жылы жарық
d = radial(W * 0.85, H * 0.12, W * 0.9, H * 0.55)
save((255, 190, 110), np.clip(1 - d, 0, 1) ** 1.6 * 0.55, "gold_glow.png")

# Финал фоны: қою көк, ортасында бирюза жарық
d = radial(W / 2, H * 0.44, W * 0.75, H * 0.42)
g = np.clip(1 - d, 0, 1) ** 1.8
bg = np.zeros((H, W, 3), np.float32)
base = np.array([2, 11, 22], np.float32)
glow = np.array([0, 191, 196], np.float32)
bg[:] = base
bg += g[..., None] * (glow - base) * 0.38
Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8), "RGB").save(f"{OUT}/end_bg.png")
print("ok")
