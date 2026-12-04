
from pathlib import Path
import csv

RAW_DIR = Path("data/raw")


def inspect_dataset():

    files = [
        file for file in RAW_DIR.iterdir()
        if file.is_file() and file.suffix.lower() in [".tsv", ".csv"]
    ]

    if len(files) == 0:
        raise FileNotFoundError(
            "No CSV/TSV dataset found in data/raw/"
        )

    if len(files) > 1:
        raise RuntimeError(
            f"Multiple files found: {[f.name for f in files]}"
        )

    file = files[0]

    delimiter = "\t" if file.suffix.lower() == ".tsv" else ","

    print("\n" + "=" * 55)
    print("AMR-INSIGHT DATASET INSPECTION")
    print("=" * 55)

    size_mb = file.stat().st_size / (1024 * 1024)

    print(f"File       : {file.name}")
    print(f"Size       : {size_mb:.2f} MB")
    print(f"Format     : {file.suffix}")

    row_count = 0
    missing = []
    samples = []

    with file.open(
        "r",
        encoding="utf-8-sig",
        errors="replace",
        newline=""
    ) as f:

        reader = csv.reader(f, delimiter=delimiter)

        headers = next(reader, None)

        if not headers:
            raise ValueError("Dataset is empty or has no header.")

        missing = [0] * len(headers)

        for row in reader:

            row_count += 1

            if len(samples) < 3:
                samples.append(row)

            for i in range(len(headers)):
                value = row[i].strip() if i < len(row) else ""

                if value.lower() in ("", "na", "n/a", "null", "none"):
                    missing[i] += 1

    print(f"\nTotal records : {row_count:,}")
    print(f"Total columns : {len(headers)}")

    print("\nCOLUMN NAMES")
    print("-" * 55)

    for column in headers:
        print(column)

    print("\nMISSING VALUES")
    print("-" * 55)

    for column, count in zip(headers, missing):
        print(f"{column}: {count:,}")

    print("\nSAMPLE RECORDS")
    print("-" * 55)

    for sample in samples:
        print(sample)

    print("\nInspection completed.")


if __name__ == "__main__":
    inspect_dataset()
