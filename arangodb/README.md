# Konfigurasi ArangoDB (`v3.12.3`)

Direktori ini berisi konfigurasi kontainer Docker dan skrip inisialisasi untuk **ArangoDB 3.12.3** (`arangodb:3.12.3`).

## Spesifikasi Kontainer

- **Image:** `arangodb:3.12.3`
- **Container Name:** `bench-arangodb`
- **Port:** `8529` (HTTP/Web UI)
- **Credentials:** `root` / `password123`
- **Resource Limits:** `4.0` CPU, `4G` RAM
- **Volume Data:** `./data:/var/lib/arangodb3`

## Menjalankan Layanan

```bash
cd arangodb
docker compose up -d
```

Setelah kontainer berjalan, ArangoDB Web UI dapat diakses di `http://localhost:8529`.

## Inisialisasi Database & Koleksi

Jalankan skrip berikut dari root repositori untuk membuat database `arxiv_bench` dan koleksi `articles`:

```bash
python arangodb/scripts/setup_db.py
```

## Menghentikan Layanan

```bash
cd arangodb
docker compose down
```
