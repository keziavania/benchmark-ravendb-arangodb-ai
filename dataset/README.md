# Dataset Cornell University arXiv

Direktori ini menyimpan skrip pengunduhan dan panduan dataset mentah **Cornell University arXiv** (`arxiv-metadata-oai-snapshot.json`).

## Mengunduh Dataset

Karena ukuran file mentah mencapai **5,40 GiB** (`5.799.438.572` byte), file `.json` dan `.json.gz` diabaikan dari pelacakan Git (`.gitignore`) dan didistribusikan melalui **GitHub Release (`dataset-v1`)**.

Jalankan perintah berikut dari root repositori untuk mengunduh, memverifikasi checksum SHA-256, dan mengekstrak dataset ke `dataset/arxiv-metadata-oai-snapshot.json`:

```bash
python dataset/download_dataset.py
```

### Opsi Tambahan

- **Simpan di direktori lain:**
  ```bash
  python dataset/download_dataset.py --output-dir D:\datasets\arxiv
  ```
- **Gunakan arsip `.gz` lokal:**
  ```bash
  python dataset/download_dataset.py --local-archive path/to/arxiv-metadata-oai-snapshot.json.gz
  ```
- **Timpa file yang sudah ada:**
  ```bash
  python dataset/download_dataset.py --force
  ```

## Langkah Berikutnya

Setelah `dataset/arxiv-metadata-oai-snapshot.json` tersedia, jalankan skrip prapemrosesan untuk membersihkan data, menghapus duplikasi, dan mengambil sampel `500.000` rekaman ke `output/arxiv_500k.jsonl`:

```bash
python preprocessing/preprocessing.py
```
