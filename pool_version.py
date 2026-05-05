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
from multiprocessing import Process, Queue, cpu_count
from PIL import Image, ImageFilter


def process_image(img_path: str, output_dir: str):
    """Actual work (same as before)."""
    img = Image.open(img_path)
    img = img.convert("L")
    img = img.filter(ImageFilter.GaussianBlur(radius=5))

    out_path = os.path.join(output_dir, os.path.basename(img_path))
    img.save(out_path)


def worker(task_queue: Queue, output_dir: str, worker_id: int):
    """Worker pulls tasks dynamically from the queue."""
    while True:
        task = task_queue.get()

        if task is None:
            # Sentinel → stop worker
            print(f"Worker {worker_id} exiting...")
            break

        process_image(task, output_dir)


def run(image_paths, output_dir="output/worker_pool_queue"):
    os.makedirs(output_dir, exist_ok=True)

    start = time.time()

    task_queue = Queue()

    # Create workers (number = CPU cores)
    workers = []
    num_workers = cpu_count()

    for i in range(num_workers):
        p = Process(target=worker, args=(task_queue, output_dir, i))
        p.start()
        workers.append(p)

    # Put tasks into queue
    for path in image_paths:
        task_queue.put(path)

    # Send stop signals (one per worker)
    for _ in workers:
        task_queue.put(None)

    # Wait for all workers to finish
    for p in workers:
        p.join()

    elapsed = time.time() - start

    print(f"[Worker Pool - Queue] processed {len(image_paths)} images in {elapsed:.3f}s "
          f"(using {num_workers} workers)")

    return elapsed


if __name__ == "__main__":
    paths = sorted(
        os.path.join("images", f)
        for f in os.listdir("images")
        if f.endswith(".png")
    )

    run(paths)