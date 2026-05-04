# Parallel Image Processing — Patterns Comparison

A practical demo of every concurrency pattern from the slide deck, applied to the same problem: **process 10 images with 2 stages (grayscale →
Gaussian blur)** and compare how each approach performs.

## Project layout

```
image_parallel_project/
├── images/                  10 test images (1200x1200 PNG)
├── output/                  Processed outputs organized by method
│   ├── sequential/          Outputs from sequential.py
│   ├── threads/             Outputs from threads_version.py
│   ├── pool/                Outputs from pool_version.py
│   ├── pipeline/            Outputs from pipeline_version.py
│   └── async/               Outputs from async_version.py
├── sequential.py            Baseline - one task at a time
├── threads_version.py       threading.Thread per image
├── pool_version.py          multiprocessing.Pool.map()
├── pipeline_version.py      3-stage pipeline with Queues
├── async_version.py         asyncio + Semaphore + run_in_executor
├── main.py                  Runs all 5, plots performance_chart.png
└── performance_chart.png    The comparison chart
```

## How to run

```bash
python main.py              # run all 5 methods, produce performance_chart.png
```

Or run any one method on its own:

```bash
python sequential.py
python threads_version.py
python pool_version.py
python pipeline_version.py
python async_version.py
```

## Method ↔ slide mapping

| File                  | Pattern                                        | Slide reference                                                                                          |
| --------------------- | ---------------------------------------------- | -------------------------------------------------------------------------------------------------------- |
| `sequential.py`       | Linear baseline                                | _Parallel Programming_ — "Sequential Version"                                                            |
| `threads_version.py`  | One thread per task, `.start() / .join()`      | _Parallel Programming_ — "I/O parallelism with threads"                                                  |
| `pool_version.py`     | `Pool(cpu_count())` + `p.map(...)`             | _Parallel Programming_ — "Parallel Version"; _Advanced Design Patterns_ — "Pool.map() → Static chunking" |
| `pipeline_version.py` | 3 stages connected by Queues, `None` sentinels | _Advanced Design Patterns_ — "Pipeline" (slides 14-17)                                                   |
| `async_version.py`    | `asyncio.gather`, Semaphore, `run_in_executor` | _Asynchronous Programming_ — "Async Version", "Limiting Concurrency", "Wrong blocking in Async"          |

## The two processes

Every method applies the same two-stage operation per image, so timings are comparable:

1. **Process 1 — Grayscale**: `img.convert("L")`
2. **Process 2 — Gaussian blur**: `img.filter(ImageFilter.GaussianBlur(radius=5))`

In `pipeline_version.py` these two processes are explicitly split across separate processes (Stage 2 does grayscale, Stage 3 does blur + save). In
every other implementation they run back-to-back in the same worker.

## What the results actually mean

The benchmark in this repo was run on a **1-core** container, so the chart looks unusual at first glance:

| Method     | Time  | Speedup             |
| ---------- | ----- | ------------------- |
| Sequential | 1.61s | 1.00x               |
| Pool       | 1.65s | 0.97x               |
| Threads    | 1.67s | 0.96x               |
| Async      | 1.68s | 0.96x               |
| Pipeline   | 2.81s | **0.57x (slower!)** |

This is exactly the lesson from the _"Parallelism isn't always faster"_ slide:

- **Only 1 CPU core available** → `Pool`, `Threads`, and `Async` can't run faster than `Sequential`. They have nothing extra to use.
- **Pipeline is _slower_** because the inter-process Queues serialize image bytes between three processes. With no parallelism gain to offset that
  serialization cost, the overhead dominates. Same lesson as the slide that warns about _"Queue overhead (serialization cost)"_.

### What you'll see on a real machine

Run `python benchmark.py` on a normal laptop (e.g., 8 cores) and the picture flips:

- **Pool** typically wins: ~5-7x faster than Sequential. CPU-bound work spread across cores — exactly what the _"CPU-bound → multiprocessing"_ slide
  predicts.
- **Threads** also speeds up (~3-5x). PIL releases the GIL during many image ops, so threads do get real parallelism here. They're lighter than
  processes (no memory duplication), so startup is faster.
- **Pipeline** speeds up too (~2-3x), but tops out at the slowest stage (_"system speed = slowest stage"_ from the Pipeline slide).
- **Async** stays around the same as `Threads` because we're using the executor under the hood; pure async only beats threads for _I/O-bound_ work
  (network, disk waits) — the _"Async → Massive I/O"_ slide.

## Pattern selection guide (from the slides)

| Use this     | When                                                                              |
| ------------ | --------------------------------------------------------------------------------- |
| `Pool`       | CPU-bound work on a multi-core box (image processing, math, parsing)              |
| `Threads`    | Any parallel I/O _or_ CPU-bound work that releases the GIL (numpy, PIL, requests) |
| `Async`      | Massive I/O (1000s of HTTP requests, websockets, scrapers)                        |
| `Pipeline`   | Multi-stage processing where stages have different bottlenecks                    |
| `Sequential` | Few tasks, fast tasks, or tasks with strict data dependencies                     |

## Why each implementation is faithful to the slides

- **Sequential** mirrors slide _"Sequential Version"_ — `for n in numbers: f(n)`.
- **Threads** uses the exact `for url in urls: t = Thread(...); t.start()` loop from the _"I/O parallelism with threads"_ slide, then a second loop to
  `.join()` them all.
- **Pool** uses the literal pattern `with Pool(cpu_count()) as p: p.map(...)` from the _"Parallel Version"_ slide.
- **Pipeline** copies the Stage1/Stage2/Stage3 + Queue + `None` sentinel shutdown pattern from the _"Pipeline"_ slides verbatim, and verifies the
  _"system speed = slowest stage"_ claim.
- **Async** uses `async def task(...)`, `asyncio.gather(...)`, and `asyncio.Semaphore` exactly as shown in the _"Async Version"_ and _"Limiting
  Concurrency"_ slides — and the `run_in_executor` step is the fix for the _"Wrong blocking in Async"_ problem the slides warn about.
