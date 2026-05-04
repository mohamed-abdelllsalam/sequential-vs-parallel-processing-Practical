"""
Generate 10 synthetic test images for the parallel processing benchmarks.
These are NOT photos - just colorful patterns to feed the pipeline.
"""
import os
import numpy as np
from PIL import Image

os.makedirs("images", exist_ok=True)

WIDTH, HEIGHT = 1200, 1200  # large enough so processing actually takes time

np.random.seed(42)

for i in range(10):
    # Build a colorful gradient + noise pattern
    x = np.linspace(0, 1, WIDTH)
    y = np.linspace(0, 1, HEIGHT)
    xx, yy = np.meshgrid(x, y)

    r = (np.sin(xx * (i + 1) * np.pi) * 127 + 128).astype(np.uint8)
    g = (np.cos(yy * (i + 2) * np.pi) * 127 + 128).astype(np.uint8)
    b = (np.sin((xx + yy) * (i + 3) * np.pi) * 127 + 128).astype(np.uint8)

    # Add some noise
    noise = np.random.randint(0, 40, (HEIGHT, WIDTH, 3), dtype=np.uint8)
    img_array = np.stack([r, g, b], axis=-1)
    img_array = np.clip(img_array.astype(int) + noise.astype(int) - 20, 0, 255).astype(np.uint8)

    img = Image.fromarray(img_array)
    img.save(f"images/img_{i:02d}.png")
    print(f"Created images/img_{i:02d}.png  ({WIDTH}x{HEIGHT})")

print("\n10 test images generated.")
