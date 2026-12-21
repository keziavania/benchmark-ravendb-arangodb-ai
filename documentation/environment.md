# Lingkungan Pengujian (*Environment*)

Dokumen ini merangkum spesifikasi kontainer, perangkat lunak, dan dependensi Python yang digunakan dalam pengujian *benchmark* **RavenDB vs. ArangoDB**.

## 1. Spesifikasi Kontainer Docker

Kedua basis data dijalankan secara terisolasi menggunakan Docker Compose dengan batas sumber daya yang identik agar perbandingan berlangsung adil (*fair comparison*):

| Parameter | RavenDB | ArangoDB |
| :--- | :--- | :--- |
| **Image** | `ravendb/ravendb:6.2-ubuntu-latest` | `arangodb:3.12.3` |
| **Container Name** | `bench-ravendb` | `bench-arangodb` |
| **Storage Engine** | Voron (B+Tree *memory-mapped*) | RocksDB (LSM-Tree) |
| **CPU Limit** | `4.0` vCPU | `4.0` vCPU |
| **Memory Limit** | `4G` RAM | `4G` RAM |
| **Port HTTP** | `8080` | `8529` |
| **Port TCP** | `38888` | — |
| **Volume Data** | `ravendb/data:/var/lib/ravendb/data` | `arangodb/data:/var/lib/arangodb3` |

## 2. Dependensi Python

Daftar pustaka Python pada `requirements.txt`:

- `ravendb>=7.0.0` — Klien resmi Python untuk RavenDB
- `python-arango>=8.0.0` — Klien resmi Python untuk ArangoDB
- `numpy` — Perhitungan statistik latensi (rata-rata, P95, P99)
- `pandas` — Pengolahan data tabular
- `matplotlib` — Pembuatan grafik hasil *benchmark*
- `sentence-transformers` — Model embedding (`all-MiniLM-L6-v2`)
- `tqdm` — Indikator progres

Instalasi dependensi:

```bash
pip install -r requirements.txt
```
