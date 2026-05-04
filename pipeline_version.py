"""
Pipeline Implementation
=======================
A 3-stage pipeline where the output of each stage is the input to the next,
exactly like the slide's diagram:

    Stage1 (load)  -->  Stage2 (grayscale)  -->  Stage3 (blur + save)

Each stage runs in its own process. They communicate through Queues, and
each stage signals the next one is done by passing a sentinel `None`.

Reference:
  - 'Advanced Design Patterns.pdf' - 'Pipeline' section (slides 14-17)
  - Sentinel-based shutdown is the 'q.put(None)' pattern from the slides.
"""
import os
import time
from multiprocessing import Process, Queue
from PIL import Image, ImageFilter
import io


# ----- Stage 1: load image bytes from disk and push them downstream -----
def stage1_load(image_paths, q1: Queue):
    for path in image_paths:
        with open(path, "rb") as f:
            data = f.read()
        q1.put((path, data))
    q1.put(None)  # sentinel - same pattern as the slide's `q1.put(None)`


# ----- Stage 2: convert to grayscale, push downstream -----
def stage2_grayscale(q1: Queue, q2: Queue):
    while True:
        item = q1.get()
        if item is None:
            q2.put(None)  # propagate the shutdown signal
            break
        path, data = item
        img = Image.open(io.BytesIO(data)).convert("L")  # Process 1: grayscale
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        q2.put((path, buf.getvalue()))


# ----- Stage 3: blur and save to disk -----
def stage3_blur_save(q2: Queue, output_dir: str):
    while True:
        item = q2.get()
        if item is None:
            break
        path, data = item
        img = Image.open(io.BytesIO(data))
        img = img.filter(ImageFilter.GaussianBlur(radius=5))  # Process 2: blur
        out_path = os.path.join(output_dir, "pipe_" + os.path.basename(path))
        img.save(out_path)


def run(image_paths, output_dir="output"):
    os.makedirs(output_dir, exist_ok=True)
    start = time.time()

    q1, q2 = Queue(), Queue()

    # Same pattern as the slide:
    # p1 = Process(target=stage1, args=(q1,))
    # p2 = Process(target=stage2, args=(q1, q2))
    # p3 = Process(target=stage3, args=(q2,))
    p1 = Process(target=stage1_load, args=(image_paths, q1))
    p2 = Process(target=stage2_grayscale, args=(q1, q2))
    p3 = Process(target=stage3_blur_save, args=(q2, output_dir))

    p1.start(); p2.start(); p3.start()
    p1.join();  p2.join();  p3.join()

    elapsed = time.time() - start
    print(f"[Pipeline]   processed {len(image_paths)} images in {elapsed:.3f}s")
    return elapsed


if __name__ == "__main__":
    paths = sorted(
        os.path.join("images", f) for f in os.listdir("images") if f.endswith(".png")
    )
    run(paths)
