"""
Multiprocessing Pool Implementation
===================================
Uses Pool.map() - the static-chunking approach from the 'Worker Pool' slide.
Each process has its own memory and runs on its own core (true parallelism).
Best for CPU-bound work like image filtering.

Reference:
  - 'Parallel Programming.pdf' slide 'Parallel Version'  (Pool + cpu_count)
  - 'Advanced Design Patterns.pdf' table 'Pool.map() -> Static chunking'
"""
import os
import time
from multiprocessing import Pool, cpu_count
from PIL import Image, ImageFilter


def process_image(img_path: str) -> str:
    """Worker function - must be top-level so it can be pickled."""
    img = Image.open(img_path)
    img = img.convert("L")                              # Process 1: grayscale
    img = img.filter(ImageFilter.GaussianBlur(radius=5))  # Process 2: blur
    out_path = os.path.join("output/pool", os.path.basename(img_path))
    os.makedirs("output/pool", exist_ok=True)
    img.save(out_path)
    return out_path


def run(image_paths, output_dir="output/pool"):
    os.makedirs(output_dir, exist_ok=True)
    start = time.time()

    # Same pattern as the slide: with Pool(cpu_count()) as p: p.map(...)
    with Pool(cpu_count()) as p:
        p.map(process_image, image_paths)

    elapsed = time.time() - start
    print(f"[Pool]       processed {len(image_paths)} images in {elapsed:.3f}s "
          f"(using {cpu_count()} cores)")
    return elapsed


if __name__ == "__main__":
    paths = sorted(
        os.path.join("images", f) for f in os.listdir("images") if f.endswith(".png")
    )
    run(paths)
