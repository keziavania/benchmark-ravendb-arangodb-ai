# Konfigurasi RavenDB (`v6.2`)

Direktori ini berisi konfigurasi kontainer Docker dan skrip inisialisasi untuk **RavenDB 6.2** (`ravendb/ravendb:6.2-ubuntu-latest`).

## Spesifikasi Kontainer

- **Image:** `ravendb/ravendb:6.2-ubuntu-latest`
- **Container Name:** `bench-ravendb`
- **Ports:** `8080` (HTTP/Studio), `38888` (TCP)
- **Resource Limits:** `4.0` CPU, `4G` RAM
- **Volume Data:** `./data:/var/lib/ravendb/data`

## Menjalankan Layanan

```bash
cd ravendb
docker compose up -d
```

Setelah kontainer berjalan, RavenDB Studio dapat diakses di `http://localhost:8080`.

## Inisialisasi Database & Index

Jalankan skrip berikut dari root repositori untuk membuat database `arxiv_bench` dan index `Articles/ByCategoryAndDate`:

```bash
python ravendb/scripts/setup_db.py
```

## Menghentikan Layanan

```bash
cd ravendb
docker compose down
```
