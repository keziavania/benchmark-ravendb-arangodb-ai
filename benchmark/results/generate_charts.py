"""Menghasilkan grafik perbandingan performa RavenDB vs. ArangoDB dari data hasil eksperimen."""

import os
import matplotlib.pyplot as plt
import numpy as np

RESULTS_DIR = os.path.dirname(os.path.abspath(__file__))
os.makedirs(RESULTS_DIR, exist_ok=True)


def mean_sd(values: list[float]) -> tuple[float, float]:
    """Menghitung rata-rata dan simpangan baku (ddof=1 jika n >= 2)."""
    arr = np.array(values, dtype=float)
    mean = float(np.mean(arr))
    sd = float(np.std(arr, ddof=1)) if len(arr) >= 2 else 0.0
    return mean, sd


# Data asli dari hasil eksekusi (screenshot Kelompok 11)
DATA = {
    "s1_time_s": {
        "raven": [325.62],
        "arango": [65.63, 46.49],
    },
    "throughput": {
        "labels": ["S1 (Bulk Insert)", "S2 (Read by Key)", "S3 (Query Filter)", "S4 (Update)"],
        "raven": [
            [1535.55],
            [816.33, 636.05],
            [19.81, 21.21],
            [72.84, 19.33],
        ],
        "arango": [
            [7618.40, 10755.67],
            [1053.89, 1196.68, 1124.20],
            [18.17, 19.17, 19.15],
            [20.87, 21.90, 21.92],
        ],
    },
    "avg_latency_ms": {
        "labels": ["S2 (Read by Key)", "S3 (Query Filter)", "S4 (Update)"],
        "raven": [
            [1.224, 1.571],
            [50.476, 47.141],
            [13.728, 51.741],
        ],
        "arango": [
            [0.948, 0.835, 0.889],
            [55.050, 52.172, 52.213],
            [47.924, 45.651, 45.618],
        ],
    },
    "tail_latency_ms": {
        "labels": ["S2 P95", "S2 P99", "S3 P95", "S3 P99", "S4 P95", "S4 P99"],
        "raven": [
            [1.426, 2.368],
            [1.643, 5.415],
            [53.453, 51.547],
            [75.530, 78.509],
            [52.874, 52.679],
            [55.961, 55.980],
        ],
        "arango": [
            [1.184, 0.959, 1.018],
            [1.422, 1.108, 1.150],
            [58.034, 54.430, 54.670],
            [62.571, 58.894, 54.914],
            [51.405, 48.421, 48.928],
            [54.123, 50.240, 51.709],
        ],
    },
    "memory_mb": {
        "raven": [1081.34],   # 1.056 GiB = 1081.34 MiB
        "arango": [302.7],    # 302.7 MiB
    },
    "disk_mb": {
        "raven": [2261.0],
        "arango": [81.0, 45.0],
    },
}


def plot_grouped(labels, raven_series, arango_series, ylabel, title, filename, fmt="%.1f", figsize=(8.5, 4.8)):
    """Membuat grafik batang berkelompok dengan error bar simpangan baku."""
    r_stats = [mean_sd(x) for x in raven_series]
    a_stats = [mean_sd(x) for x in arango_series]

    r_means = [m for m, _ in r_stats]
    r_sds = [s for _, s in r_stats]
    a_means = [m for m, _ in a_stats]
    a_sds = [s for _, s in a_stats]

    x = np.arange(len(labels))
    width = 0.36

    fig, ax = plt.subplots(figsize=figsize)
    rects1 = ax.bar(x - width / 2, r_means, width, yerr=r_sds, capsize=4, label="RavenDB 6.2", color="#9333ea")
    rects2 = ax.bar(x + width / 2, a_means, width, yerr=a_sds, capsize=4, label="ArangoDB 3.12.3", color="#16a34a")

    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.legend()
    ax.grid(axis="y", linestyle="--", alpha=0.5)

    ax.bar_label(rects1, fmt=fmt, padding=3, fontsize=8)
    ax.bar_label(rects2, fmt=fmt, padding=3, fontsize=8)

    fig.tight_layout()
    out_path = os.path.join(RESULTS_DIR, filename)
    plt.savefig(out_path, dpi=300)
    plt.close()
    print(f"Tersimpan: {out_path}")


def plot_two_bars(raven_vals, arango_vals, ylabel, title, filename, fmt="%.2f"):
    """Membuat grafik batang dua kolom untuk membandingkan RavenDB dan ArangoDB."""
    r_m, r_sd = mean_sd(raven_vals)
    a_m, a_sd = mean_sd(arango_vals)

    fig, ax = plt.subplots(figsize=(6.2, 4.4))
    bars = ax.bar(
        ["RavenDB 6.2", "ArangoDB 3.12.3"],
        [r_m, a_m],
        yerr=[r_sd, a_sd],
        capsize=6,
        color=["#9333ea", "#16a34a"],
        width=0.48,
    )
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    ax.bar_label(bars, fmt=fmt, padding=4)

    fig.tight_layout()
    out_path = os.path.join(RESULTS_DIR, filename)
    plt.savefig(out_path, dpi=300)
    plt.close()
    print(f"Tersimpan: {out_path}")


def main():
    # Gambar 5.1 (Throughput S1-S4) & gambar_5_2_throughput.png
    plot_grouped(
        DATA["throughput"]["labels"],
        DATA["throughput"]["raven"],
        DATA["throughput"]["arango"],
        "Throughput (ops/detik)",
        "Perbandingan Throughput RavenDB vs. ArangoDB (S1–S4)",
        "gambar_5_2_throughput.png",
        fmt="%.1f",
    )

    # Gambar 5.2 (Average Latency S2-S4)
    plot_grouped(
        DATA["avg_latency_ms"]["labels"],
        DATA["avg_latency_ms"]["raven"],
        DATA["avg_latency_ms"]["arango"],
        "Average Latency (ms)",
        "Perbandingan Rata-rata Latensi Skenario S2–S4",
        "gambar_5_3_avg_latency.png",
        fmt="%.2f",
    )

    # Gambar 5.3 (Tail Latency P95 & P99)
    plot_grouped(
        DATA["tail_latency_ms"]["labels"],
        DATA["tail_latency_ms"]["raven"],
        DATA["tail_latency_ms"]["arango"],
        "Tail Latency (ms)",
        "Perbandingan Tail Latency (P95 dan P99 dalam ms)",
        "gambar_5_5_tail_latency.png",
        fmt="%.2f",
        figsize=(9.5, 4.8),
    )

    # Gambar 5.4 (S1 Waktu Bulk Insert)
    plot_two_bars(
        DATA["s1_time_s"]["raven"],
        DATA["s1_time_s"]["arango"],
        "Waktu Eksekusi (detik)",
        "Perbandingan Waktu Bulk Insert 500K Dokumen (S1)",
        "gambar_5_1_s1_waktu.png",
        fmt="%.2f",
    )

    # Gambar Resource (Memori & Disk)
    plot_grouped(
        ["Peak RAM (MiB)", "Ukuran Disk (MB)"],
        [DATA["memory_mb"]["raven"], DATA["disk_mb"]["raven"]],
        [DATA["memory_mb"]["arango"], DATA["disk_mb"]["arango"]],
        "Kapasitas (MB / MiB)",
        "Perbandingan Penggunaan Memori Puncak & Ukuran Disk",
        "gambar_5_4_resource.png",
        fmt="%.1f",
        figsize=(7.0, 4.6),
    )

    # Gambar terpisah Memori (5.5) dan Disk (5.6) untuk laporan
    plot_two_bars(
        DATA["memory_mb"]["raven"],
        DATA["memory_mb"]["arango"],
        "Penggunaan Memori (MiB)",
        "Perbandingan Penggunaan Memori Maksimum (MiB)",
        "gambar_5_6_memory.png",
        fmt="%.1f",
    )
    plot_two_bars(
        DATA["disk_mb"]["raven"],
        DATA["disk_mb"]["arango"],
        "Ukuran Penyimpanan Disk (MB)",
        "Perbandingan Ukuran Penyimpanan Disk (MB)",
        "gambar_5_7_disk.png",
        fmt="%.1f",
    )


if __name__ == "__main__":
    main()
