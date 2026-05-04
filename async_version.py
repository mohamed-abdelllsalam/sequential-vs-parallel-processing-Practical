"""
Async Implementation
====================
Uses asyncio with the `gather` pattern from the slides. PIL's image ops are
blocking (CPU work), so we wrap them with `run_in_executor` - this is the
correct way to handle the 'Wrong blocking in Async' problem from the slide.

Async shines for I/O-bound work (the slide says: 'Async -> Massive I/O').
Image processing is CPU-bound, so async by itself wouldn't help - but the
event loop + executor pattern still lets us overlap the file I/O with CPU work.

Reference:
  - 'Asynchronous Programming.pdf' slide 'Async Version' (asyncio.gather)
  - 'Asynchronous Programming.pdf' slide 'Wrong blocking in Async'
  - 'Asynchronous Programming.pdf' slide 'Limiting Concurrency' (Semaphore)
"""
import os
import time
import asyncio
from PIL import Image, ImageFilter


def _process_blocking(img_path: str, output_dir: str) -> str:
    """The actual blocking work - runs inside an executor thread."""
    img = Image.open(img_path)
    img = img.convert("L")                              # Process 1: grayscale
    img = img.filter(ImageFilter.GaussianBlur(radius=5))  # Process 2: blur
    out_path = os.path.join(output_dir, "async_" + os.path.basename(img_path))
    img.save(out_path)
    return out_path


async def process_image(img_path: str, output_dir: str, sem: asyncio.Semaphore) -> str:
    """Coroutine wrapper - same shape as the slide's `async def task(...)`."""
    async with sem:
        loop = asyncio.get_event_loop()
        # Offload the CPU work so the event loop isn't blocked (avoids the
        # 'Wrong blocking in Async' problem from the slide).
        return await loop.run_in_executor(None, _process_blocking, img_path, output_dir)


async def main(image_paths, output_dir):
    # Semaphore created INSIDE main() so it's bound to the current event loop.
    # Same idea as the 'Limiting Concurrency' slide.
    sem = asyncio.Semaphore(8)
    # Same pattern as the slide: await asyncio.gather(task(...), task(...), ...)
    await asyncio.gather(*(process_image(p, output_dir, sem) for p in image_paths))


def run(image_paths, output_dir="output"):
    os.makedirs(output_dir, exist_ok=True)
    start = time.time()

    asyncio.run(main(image_paths, output_dir))

    elapsed = time.time() - start
    print(f"[Async]      processed {len(image_paths)} images in {elapsed:.3f}s")
    return elapsed


if __name__ == "__main__":
    paths = sorted(
        os.path.join("images", f) for f in os.listdir("images") if f.endswith(".png")
    )
    run(paths)
