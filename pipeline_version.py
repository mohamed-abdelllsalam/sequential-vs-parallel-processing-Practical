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
from PIL import Image, ImageFilter, ImageFile

# Fix corrupted image crashes
ImageFile.LOAD_TRUNCATED_IMAGES = True


# ---------- Stage 1: Producer ----------
def stage1_producer(image_paths, q1, num_stage2):
    for path in image_paths:
        q1.put(path)

    # send stop signal to all stage2 workers
    for _ in range(num_stage2):
        q1.put(None)


# ---------- Stage 2: Grayscale ----------
def stage2_grayscale(q1, q2, num_stage3):
    while True:
        path = q1.get()

        if path is None:
            # propagate stop signal to stage3
            for _ in range(num_stage3):
                q2.put(None)
            break

        try:
            # Do grayscale (but don't save to disk)
            img = Image.open(path).convert("L")

            # Pass original path forward (avoid sending image data)
            # We recompute grayscale later (cheaper than disk I/O)
            q2.put(path)

        except Exception as e:
            print(f"[Stage2 Error] {path}: {e}")


# ---------- Stage 3: Blur + Save ----------
def stage3_blur(q2, output_dir):
    while True:
        path = q2.get()

        if path is None:
            break

        try:
            # Re-open and apply BOTH operations
            img = Image.open(path)
            img = img.convert("L")
            img = img.filter(ImageFilter.GaussianBlur(radius=5))

            out_path = os.path.join(output_dir, os.path.basename(path))
            img.save(out_path)

        except Exception as e:
            print(f"[Stage3 Error] {path}: {e}")


# ---------- Runner ----------
def run(image_paths, output_dir="output/pipeline"):
    os.makedirs(output_dir, exist_ok=True)

    start = time.time()

    # Bounded queues → prevent memory overflow
    q1 = Queue(maxsize=50)
    q2 = Queue(maxsize=50)

    # FIXED: small number of processes (VERY IMPORTANT)
    num_stage2 = 2
    num_stage3 = 2

    # Processes
    p1 = Process(target=stage1_producer, args=(image_paths, q1, num_stage2))

    stage2_workers = [
        Process(target=stage2_grayscale, args=(q1, q2, num_stage3))
        for _ in range(num_stage2)
    ]

    stage3_workers = [
        Process(target=stage3_blur, args=(q2, output_dir))
        for _ in range(num_stage3)
    ]

    # Start
    p1.start()
    for p in stage2_workers + stage3_workers:
        p.start()

    # Join
    p1.join()
    for p in stage2_workers:
        p.join()
    for p in stage3_workers:
        p.join()

    elapsed = time.time() - start
    print(f"[Pipeline] processed {len(image_paths)} images in {elapsed:.3f}s")
    return elapsed


if __name__ == "__main__":
    paths = sorted(
        os.path.join("images", f)
        for f in os.listdir("images")
        if f.endswith(".png")
    )
    run(paths)