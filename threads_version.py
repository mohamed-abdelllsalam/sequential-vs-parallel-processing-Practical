"""
Threads Implementation
======================
Spawns one thread per image. Threads share memory and are great for I/O-bound work.
PIL releases the GIL during many image ops, so we get real parallelism for the
filter calls too.

Reference:
  - 'Parallel Programming.pdf' slide 'I/O parallelism with threads'
  - 'Parallel Programming.pdf' slide 'Two types of tasks' (Threads -> I/O)
"""
import os
import time
import threading
from PIL import Image, ImageFilter


def process_image(img_path: str, output_dir: str) -> None:
    """Same two-stage pipeline as the sequential version."""
    img = Image.open(img_path)
    img = img.convert("L")                              # Process 1: grayscale
    img = img.filter(ImageFilter.GaussianBlur(radius=5))  # Process 2: blur
    out_path = os.path.join(output_dir, "thr_" + os.path.basename(img_path))
    img.save(out_path)


def run(image_paths, output_dir="output"):
    os.makedirs(output_dir, exist_ok=True)
    start = time.time()

    threads = []
    for path in image_paths:
        # Same pattern as the slide: threading.Thread(target=..., args=(...,))
        t = threading.Thread(target=process_image, args=(path, output_dir))
        t.start()
        threads.append(t)

    # Join all threads (the slide also calls .join() on each)
    for t in threads:
        t.join()

    elapsed = time.time() - start
    print(f"[Threads]    processed {len(image_paths)} images in {elapsed:.3f}s")
    return elapsed


if __name__ == "__main__":
    paths = sorted(
        os.path.join("images", f) for f in os.listdir("images") if f.endswith(".png")
    )
    run(paths)
