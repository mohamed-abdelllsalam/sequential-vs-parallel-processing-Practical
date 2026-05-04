"""
Sequential Implementation
=========================
Processes images one-by-one in linear order (the baseline from the slides).
No parallelism, no overhead - just a straightforward for-loop.

Reference: 'Parallel Programming.pdf' - slide 'Sequential Version'
"""
import os
import time
from PIL import Image, ImageFilter


def process_image(img_path: str, output_dir: str) -> str:
    """Apply two processes sequentially: grayscale -> blur."""
    img = Image.open(img_path)

    # Process 1: grayscale
    img = img.convert("L")

    # Process 2: Gaussian blur
    img = img.filter(ImageFilter.GaussianBlur(radius=5))

    out_path = os.path.join(output_dir, os.path.basename(img_path))
    img.save(out_path)
    return out_path


def run(image_paths, output_dir="output/sequential"):
    os.makedirs(output_dir, exist_ok=True)
    start = time.time()

    for path in image_paths:
        process_image(path, output_dir)

    elapsed = time.time() - start
    print(f"[Sequential] processed {len(image_paths)} images in {elapsed:.3f}s")
    return elapsed


if __name__ == "__main__":
    paths = sorted(
        os.path.join("images", f) for f in os.listdir("images") if f.endswith(".png")
    )
    run(paths)
