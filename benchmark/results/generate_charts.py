import matplotlib.pyplot as plt
import numpy as np
import os

RESULTS_DIR = os.path.dirname(os.path.abspath(__file__))
os.makedirs(RESULTS_DIR, exist_ok=True)

# ==========================================
# GANTI ANGKA [Run1, Run2, Run3] DENGAN DATA ASLI KALIAN
# ==========================================
data = {
    "S1_Waktu_s": {
        "raven": [0, 0, 0],
        "arango": [0, 0, 0],
        "ylabel": "Waktu Eksekusi (detik)",
        "title": "Perbandingan Waktu Bulk Insert 500K Dokumen (S1)",
        "file": os.path.join(RESULTS_DIR, "gambar_5_1_s1_waktu.png"),
        "lower_better": True
    },
    "Throughput_S2_S4": {
        "labels": ["S2 (Read by Key)", "S3 (Query Filter)", "S4 (Update)"],
        "raven": [
            [0, 0, 0],  # S2
            [0, 0, 0],  # S3
            [0, 0, 0],  # S4
        ],
        "arango": [
            [0, 0, 0],  # S2
            [0, 0, 0],  # S3
            [0, 0, 0],  # S4
        ],
        "ylabel": "Throughput (ops/detik)",
        "title": "Perbandingan Throughput Skenario S2–S4",
        "file": os.path.join(RESULTS_DIR, "gambar_5_2_throughput.png")
    },
    "Avg_Latency": {
        "labels": ["S2 (Read by Key)", "S3 (Query Filter)", "S4 (Update)"],
        "raven": [
            [0, 0, 0],  # S2
            [0, 0, 0],  # S3
            [0, 0, 0],  # S4
        ],
        "arango": [
            [0, 0, 0],  # S2
            [0, 0, 0],  # S3
            [0, 0, 0],  # S4
        ],
        "ylabel": "Average Latency (ms)",
        "title": "Perbandingan Rata-rata Latensi Skenario S2–S4",
        "file": os.path.join(RESULTS_DIR, "gambar_5_3_avg_latency.png")
    },
    "Resource_RAM_Disk": {
        "labels": ["Peak RAM (MB)", "Ukuran Disk (MB)"],
        "raven": [
            [0, 0, 0],  # Peak RAM
            [0, 0, 0],  # Disk Size
        ],
        "arango": [
            [0, 0, 0],  # Peak RAM
            [0, 0, 0],  # Disk Size
        ],
        "ylabel": "Kapasitas (MB)",
        "title": "Perbandingan Penggunaan Memori Puncak & Ukuran Disk",
        "file": os.path.join(RESULTS_DIR, "gambar_5_4_resource.png")
    }
}

def plot_grouped(key, cfg):
    labels = cfg["labels"]
    r_means = [np.mean(x) for x in cfg["raven"]]
    r_sds   = [np.std(x, ddof=1) for x in cfg["raven"]]
    a_means = [np.mean(x) for x in cfg["arango"]]
    a_sds   = [np.std(x, ddof=1) for x in cfg["arango"]]

    x = np.arange(len(labels))
    width = 0.35

    fig, ax = plt.subplots(figsize=(8, 5))
    rects1 = ax.bar(x - width/2, r_means, width, yerr=r_sds, capsize=5, label='RavenDB 6.2', color='#9333ea')
    rects2 = ax.bar(x + width/2, a_means, width, yerr=a_sds, capsize=5, label='ArangoDB 3.12.3', color='#16a34a')

    ax.set_ylabel(cfg["ylabel"])
    ax.set_title(cfg["title"])
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.legend()
    ax.grid(axis='y', linestyle='--', alpha=0.5)

    ax.bar_label(rects1, fmt='%.1f', padding=3)
    ax.bar_label(rects2, fmt='%.1f', padding=3)

    fig.tight_layout()
    plt.savefig(cfg["file"], dpi=300)
    plt.close()
    print(f"Tersimpan: {cfg['file']}")

def main():
    # Grafik 1: S1 Waktu Bulk Insert
    c1 = data["S1_Waktu_s"]
    fig, ax = plt.subplots(figsize=(6, 4.5))
    means = [np.mean(c1["raven"]), np.mean(c1["arango"])]
    sds = [np.std(c1["raven"], ddof=1), np.std(c1["arango"], ddof=1)]
    bars = ax.bar(["RavenDB 6.2", "ArangoDB 3.12.3"], means, yerr=sds, capsize=6, color=['#9333ea', '#16a34a'], width=0.5)
    ax.set_ylabel(c1["ylabel"])
    ax.set_title(c1["title"])
    ax.grid(axis='y', linestyle='--', alpha=0.5)
    ax.bar_label(bars, fmt='%.2f', padding=4)
    fig.tight_layout()
    plt.savefig(c1["file"], dpi=300)
    plt.close()
    print(f"Tersimpan: {c1['file']}")

    # Grafik 2, 3, 4
    plot_grouped("Throughput_S2_S4", data["Throughput_S2_S4"])
    plot_grouped("Avg_Latency", data["Avg_Latency"])
    plot_grouped("Resource_RAM_Disk", data["Resource_RAM_Disk"])

if __name__ == "__main__":
    main()