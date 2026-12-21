# Benchmark Basis Data NoSQL untuk Kebutuhan Sistem AI: RavenDB vs. ArangoDB

[![Institut Teknologi Del](https://img.shields.io/badge/Institut%20Teknologi%20Del-FITE-1E3A5F)](https://www.del.ac.id/)
[![Course](https://img.shields.io/badge/Mata%20Kuliah-12S3102%20Basis%20Data%20Lanjut-2563EB)]()
[![Databases](https://img.shields.io/badge/NoSQL-RavenDB%20vs.%20ArangoDB-0F766E)]()
[![Dataset](https://img.shields.io/badge/Dataset-Cornell%20arXiv-B45309)](https://www.kaggle.com/datasets/Cornell-University/arxiv)

Repositori ini berisi seluruh konfigurasi kontainer Docker, skrip prapemrosesan dataset **Cornell University arXiv**, kode pengujian *benchmark*, hasil visualisasi grafik, dokumentasi metodologi, serta referensi laporan dan paper JICSA untuk Proyek Besar Mata Kuliah **12S3102 Basis Data Lanjut**, Program Studi S1 Sistem Informasi, Fakultas Informatika dan Teknik Elektro (FITE), Institut Teknologi Del.

---

## Anggota Kelompok 11 & Pembagian Peran

| No | Nama Lengkap | NIM | Peran & Tanggung Jawab Utama |
| :-: | :--- | :-: | :--- |
| 1 | **Petra** | `12S24002` | Ketua Proyek, Penanggung Jawab Utama **RavenDB** (Profil Dimensi 1–7 & Eksperimen RavenDB), Konfigurasi Docker |
| 2 | **Kezia Vania Pasaribu** | `12S24009` | Penanggung Jawab Utama **ArangoDB** (Profil Dimensi 1–7 & Eksperimen ArangoDB), Manajemen Referensi, Analisis Kebutuhan AI & Studi Kasus |
| 3 | **Rahel Juri Elisabet Silaban** | `12S24054` | Koordinator Dataset arXiv, Skrip Metrik & Grafik, Sintesis Literatur & Finalisasi Paper JICSA |

---

## Struktur Repositori

```text
benchmark-ravendb-arangodb-ai/
├── README.md
├── requirements.txt
├── dataset/
│   ├── README.md
│   └── download_dataset.py
├── preprocessing/
│   └── preprocessing.py
├── ravendb/
│   ├── docker-compose.yml
│   ├── scripts/
│   │   └── setup_db.py
│   └── README.md
├── arangodb/
│   ├── docker-compose.yml
│   ├── scripts/
│   │   └── setup_db.py
│   └── README.md
├── benchmark/
│   ├── insert_test.py
│   ├── read_test.py
│   ├── query_test.py
│   ├── update_test.py
│   └── results/
├── documentation/
│   ├── environment.md
│   └── methodology.md
├── report/
│   └── laporan.pdf
└── paper/
    └── paper-jicsa.pdf
```

---

## Gambaran Umum Proyek

Sistem kecerdasan buatan (AI) modern—khususnya *Retrieval-Augmented Generation* (RAG), *GraphRAG*, dan *agentic AI*—membutuhkan infrastruktur penyimpanan yang mampu mengelola dokumen ilmiah semi-terstruktur, relasi graf antarentitas, dan *dense vector embeddings* secara efisien. Proyek ini membandingkan secara sistematis dua basis data NoSQL dengan arsitektur yang kontras:

1. **RavenDB (`v6.2`):** Basis data berorientasi dokumen (*document-oriented*) dengan dukungan transaksi **ACID penuh lintas dokumen**, *storage engine* **Voron (B+Tree *memory-mapped*)**, bahasa kueri **RQL**, *auto-indexing*, serta pencarian vektor terintegrasi.
2. **ArangoDB (`v3.12.3`):** Basis data *native multi-model* yang menyatukan model **Document, Property Graph, dan Key-Value** dalam satu *engine* berbasis **RocksDB (LSM-Tree)** dengan bahasa kueri terpadu **AQL** serta indeks vektor **HNSW**.

---

## Alur Eksekusi Cepat (*Quick Start*)

1. **Instalasi Dependensi Python:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Unduh & Prapemrosesan Dataset:**
   ```bash
   python dataset/download_dataset.py
   python preprocessing/preprocessing.py
   ```
   Lihat [dataset/README.md](dataset/README.md) untuk opsi penyimpanan dan detail checksum.

3. **Jalankan Kontainer Database & Inisialisasi:**
   ```bash
   # RavenDB
   docker compose -f ravendb/docker-compose.yml up -d
   python ravendb/scripts/setup_db.py

   # ArangoDB
   docker compose -f arangodb/docker-compose.yml up -d
   python arangodb/scripts/setup_db.py
   ```

4. **Jalankan Pengujian Benchmark (S1–S4):**
   ```bash
   python benchmark/insert_test.py --db all
   python benchmark/read_test.py --db all
   python benchmark/query_test.py --db all
   python benchmark/update_test.py --db all
   ```

Detail lingkungan dan metodologi pengujian tersedia di [documentation/environment.md](documentation/environment.md) dan [documentation/methodology.md](documentation/methodology.md).
