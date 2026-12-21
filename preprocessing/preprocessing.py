
import json
import random
import re
from pathlib import Path

# ==========================================
# KONFIGURASI
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "dataset" / "arxiv-metadata-oai-snapshot.json"
TEMP_FILE = BASE_DIR / "output" / "arxiv_clean_unique.jsonl"
OUTPUT_FILE = BASE_DIR / "output" / "arxiv_500k.jsonl"

TARGET_RECORDS = 500_000
RANDOM_SEED = 42

# ==========================================
# FUNGSI PEMBERSIHAN
# ==========================================

def clean_text(value):
    """Membersihkan spasi berlebih pada teks."""
    if value is None:
        return None

    value = str(value)
    value = re.sub(r"\s+", " ", value).strip()

    return value if value else None


def normalize_record(data):
    """Mengubah metadata menjadi struktur JSON yang seragam."""

    arxiv_id = clean_text(data.get("id"))
    title = clean_text(data.get("title"))

    # ID dan judul wajib tersedia
    if not arxiv_id or not title:
        return None

    authors = clean_text(data.get("authors"))
    abstract = clean_text(data.get("abstract"))

    # Ubah kategori menjadi array
    raw_categories = clean_text(data.get("categories"))
    categories = (
        raw_categories.split()
        if raw_categories
        else []
    )

    # Pertahankan informasi versi
    versions = data.get("versions") or []

    if not isinstance(versions, list):
        versions = []

    return {
        "arxiv_id": arxiv_id,
        "title": title,
        "authors": authors,
        "abstract": abstract,
        "categories": categories,
        "doi": clean_text(data.get("doi")),
        "journal_ref": clean_text(data.get("journal-ref")),
        "comments": clean_text(data.get("comments")),
        "versions": versions
    }


# ==========================================
# TAHAP 1: PEMBERSIHAN DAN HAPUS DUPLIKASI
# ==========================================

def clean_and_deduplicate():

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"File dataset tidak ditemukan: {INPUT_FILE}"
        )

    TEMP_FILE.parent.mkdir(parents=True, exist_ok=True)

    seen_ids = set()

    total_read = 0
    invalid_json = 0
    invalid_records = 0
    duplicates = 0
    valid_records = 0

    print("\nTAHAP 1: Membersihkan dataset...")

    with INPUT_FILE.open("r", encoding="utf-8") as source, \
         TEMP_FILE.open("w", encoding="utf-8") as target:

        for line in source:
            total_read += 1

            try:
                data = json.loads(line)
            except json.JSONDecodeError:
                invalid_json += 1
                continue

            record = normalize_record(data)

            if record is None:
                invalid_records += 1
                continue

            arxiv_id = record["arxiv_id"]

            if arxiv_id in seen_ids:
                duplicates += 1
                continue

            seen_ids.add(arxiv_id)

            target.write(
                json.dumps(record, ensure_ascii=False) + "\n"
            )

            valid_records += 1

            if total_read % 100_000 == 0:
                print(f"Sudah diperiksa: {total_read:,} baris")

    print("\nHasil pembersihan:")
    print(f"Total dibaca       : {total_read:,}")
    print(f"JSON tidak valid   : {invalid_json:,}")
    print(f"Record tidak valid : {invalid_records:,}")
    print(f"Duplikasi          : {duplicates:,}")
    print(f"Record unik        : {valid_records:,}")

    return valid_records


# ==========================================
# TAHAP 2: PILIH 500.000 RECORD
# ==========================================

def sample_records(total_records):

    if total_records < TARGET_RECORDS:
        raise ValueError(
            f"Data unik hanya {total_records:,}, "
            f"sedangkan target {TARGET_RECORDS:,}."
        )

    print("\nTAHAP 2: Memilih 500.000 record...")

    random.seed(RANDOM_SEED)

    selected_indices = set(
        random.sample(range(total_records), TARGET_RECORDS)
    )

    print("Sampel berhasil ditentukan.")

    # ======================================
    # TAHAP 3: EKSPOR KE JSONL
    # ======================================

    print("\nTAHAP 3: Membuat file JSONL...")

    selected_count = 0

    with TEMP_FILE.open("r", encoding="utf-8") as source, \
         OUTPUT_FILE.open("w", encoding="utf-8") as target:

        for index, line in enumerate(source):

            if index not in selected_indices:
                continue

            record = json.loads(line)

            # ID internal yang aman untuk kedua database
            selected_count += 1
            record["id"] = f"paper_{selected_count:06d}"

            target.write(
                json.dumps(record, ensure_ascii=False) + "\n"
            )

    print(f"Record diekspor: {selected_count:,}")


# ==========================================
# TAHAP 4: LAPORAN HASIL
# ==========================================

def show_result():

    print("\nPREPROCESSING SELESAI")
    print("------------------------------")
    print(f"File output : {OUTPUT_FILE}")
    print(f"Jumlah data : {TARGET_RECORDS:,}")
    print(f"Ukuran file : {OUTPUT_FILE.stat().st_size / (1024**2):.2f} MB")

    print("\nContoh record pertama:")

    with OUTPUT_FILE.open("r", encoding="utf-8") as file:
        first_line = file.readline()
        print(json.dumps(
            json.loads(first_line),
            indent=2,
            ensure_ascii=False
        ))


# ==========================================
# PROGRAM UTAMA
# ==========================================

if __name__ == "__main__":

    print("================================")
    print("ARXIV DATASET PREPROCESSING")
    print("Target: 500.000 records")
    print("================================")

    total = clean_and_deduplicate()

    sample_records(total)

    show_result()
