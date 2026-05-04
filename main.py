"""
Main Benchmark + Visualization
==============================
Runs every implementation on the same 10 images, collects the elapsed times,
and produces a comparison chart (performance_chart.png).

Each implementation is run multiple times and the median is used to reduce
noise from cold caches and OS scheduling.

Usage:
    python main.py
"""
import os
import sys
import time
import statistics
import matplotlib.pyplot as plt

import sequential
import threads_version
import pool_version
import pipeline_version
import async_version


RUNS_PER_METHOD = 3   # repeat each method this many times, take the median


def get_image_paths():
    return sorted(
        os.path.join("images", f) for f in os.listdir("images") 
        if f.lower().endswith((".png", ".jpg", ".jpeg"))
    )


def benchmark(name, run_fn, image_paths):
    """Run `run_fn` multiple times and return the median elapsed time."""
    times = []
    for i in range(RUNS_PER_METHOD):
        elapsed = run_fn(image_paths)
        times.append(elapsed)
    median = statistics.median(times)
    print(f"  -> median: {median:.3f}s   all runs: "
          f"{[f'{t:.3f}' for t in times]}\n")
    return median


def main():
    image_paths = get_image_paths()
    print(f"Benchmarking with {len(image_paths)} images, "
          f"{RUNS_PER_METHOD} runs each.\n")

    methods = [
        ("Sequential", sequential.run),
        ("Threads",    threads_version.run),
        ("Pool",       pool_version.run),
        ("Pipeline",   pipeline_version.run),
        ("Async",      async_version.run),
    ]

    results = {}
    for name, fn in methods:
        print(f"--- {name} ---")
        results[name] = benchmark(name, fn, image_paths)

    # ---- Print summary ----
    print("\n" + "=" * 50)
    print("SUMMARY (lower = faster)")
    print("=" * 50)
    baseline = results["Sequential"]
    for name, t in sorted(results.items(), key=lambda x: x[1]):
        speedup = baseline / t
        print(f"  {name:12s}  {t:6.3f}s   speedup vs Sequential: {speedup:.2f}x")

    # ---- Plot ----
    plot(results)


def plot(results):
    """Create a bar chart comparing the methods."""
    # Sort fastest -> slowest for nicer reading
    sorted_items = sorted(results.items(), key=lambda x: x[1])
    names = [n for n, _ in sorted_items]
    times = [t for _, t in sorted_items]

    # Color by category
    colors = []
    palette = {
        "Sequential": "#888888",
        "Threads":    "#3498db",
        "Pool":       "#27ae60",
        "Pipeline":   "#e67e22",
        "Async":      "#9b59b6",
    }
    colors = [palette[n] for n in names]

    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.bar(names, times, color=colors, edgecolor="black")

    # Annotate each bar with the time and speedup vs sequential
    baseline = results["Sequential"]
    for bar, name in zip(bars, names):
        h = bar.get_height()
        speedup = baseline / h
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            h + max(times) * 0.01,
            f"{h:.2f}s\n({speedup:.2f}x)",
            ha="center", va="bottom", fontsize=10, fontweight="bold",
        )

    ax.set_ylabel("Time (seconds)", fontsize=12)
    ax.set_title("Parallel Image Processing - Performance Comparison\n"
                 "(grayscale + Gaussian blur on 10 images)",
                 fontsize=13, fontweight="bold")
    ax.set_ylim(0, max(times) * 1.20)
    ax.grid(axis="y", linestyle="--", alpha=0.5)

    plt.tight_layout()
    plt.savefig("performance_chart.png", dpi=130)
    print("\nSaved chart: performance_chart.png")


if __name__ == "__main__":
    main()
