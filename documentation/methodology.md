# Metodologi Pengujian (*Benchmark Methodology*)

Dokumen ini menjelaskan tahapan prapemrosesan data, skenario pengujian, dan metrik evaluasi yang digunakan dalam proyek *benchmark* **RavenDB 6.2** dan **ArangoDB 3.12.3**.

## 1. Prapemrosesan Dataset

Sumber data berasal dari **Cornell University arXiv Dataset** (`arxiv-metadata-oai-snapshot.json`). Skrip [preprocessing.py](../preprocessing/preprocessing.py) melakukan:

1. **Pembersihan & Normalisasi:** Menghapus spasi berlebih, memvalidasi keberadaan `id` dan `title`, serta mengubah field `categories` menjadi array.
2. **Deduplikasi:** Menghapus rekaman duplikat berdasarkan `arxiv_id`.
3. **Sampling Acak:** Mengambil `500.000` rekaman unik secara acak dengan `RANDOM_SEED = 42` dan mengekspornya ke `output/arxiv_500k.jsonl` dengan ID internal `paper_000001` s.d. `paper_500000`.

## 2. Skenario Pengujian

Pengujian dijalankan melalui empat skrip terpisah di direktori `benchmark/`:

| Skenario | Skrip | Deskripsi Beban Kerja | Skala Uji |
| :--- | :--- | :--- | :--- |
| **S1** | `benchmark/insert_test.py` | *Bulk Insert* dokumen secara bertahap (`BATCH_SIZE = 1000`) | `500.000` dokumen |
| **S2** | `benchmark/read_test.py` | *Read by Key* secara acak berdasarkan ID dokumen | `10.000` operasi |
| **S3** | `benchmark/query_test.py` | *Query Filter & Agregasi* kategori `cs.*` menggunakan RQL (RavenDB) dan AQL (ArangoDB) | `50` eksekusi kueri |
| **S4** | `benchmark/update_test.py` | *Update* atribut `bench_updated: true` pada dokumen acak | `10.000` operasi |

## 3. Metrik Evaluasi

Setiap skenario mencatat:
- **Total Waktu Eksekusi** (detik)
- **Throughput** (`ops/detik`)
- **Latensi** (milidetik): Rata-rata (*Average*), Persentil ke-95 (*P95*), dan Persentil ke-99 (*P99*)
- **Konsumsi Sumber Daya**: Penggunaan memori puncak (*Peak RAM*) dan ukuran disk (*Disk Size*)

Visualisasi grafik hasil pengujian disimpan di `benchmark/results/` dan dapat dihasilkan ulang menggunakan `benchmark/results/generate_charts.py`.
