#!/usr/bin/env python
"""
Simple field length check - ASCII output only
"""
import csv
import os
import sys

CSV_FILE_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'ceRNA_ref.csv')

FIELD_MAX_LENGTHS = {
    'mirna': 200,
    'cerna': 200,
    'species': 100,
    'database': 200,
    'cerna_type': 20,
}

CSV_TO_MODEL_MAP = {
    'miRNA': 'mirna',
    'ceRNA': 'cerna',
    'species': 'species',
    'database': 'database',
    'type': 'cerna_type',
}

def main():
    print("Checking CSV field lengths...")
    print(f"CSV file: {CSV_FILE_PATH}")

    max_lengths = {field: 0 for field in CSV_TO_MODEL_MAP.keys()}
    exceed_counts = {field: 0 for field in CSV_TO_MODEL_MAP.keys()}
    total_rows = 0

    try:
        with open(CSV_FILE_PATH, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)

            for row in reader:
                total_rows += 1

                for csv_field in max_lengths.keys():
                    value = row.get(csv_field, '').strip()
                    length = len(value)
                    if length > max_lengths[csv_field]:
                        max_lengths[csv_field] = length

                    model_field = CSV_TO_MODEL_MAP.get(csv_field)
                    if model_field and model_field in FIELD_MAX_LENGTHS:
                        if length > FIELD_MAX_LENGTHS[model_field]:
                            exceed_counts[csv_field] += 1

                if total_rows % 1000000 == 0:
                    print(f"  Processed {total_rows:,} rows...")

        print(f"\nTotal rows: {total_rows:,}")
        print("\nMaximum lengths found:")
        for field, max_len in max_lengths.items():
            model_field = CSV_TO_MODEL_MAP.get(field)
            max_allowed = FIELD_MAX_LENGTHS.get(model_field, 999) if model_field else 999
            status = "OK" if max_len <= max_allowed else "EXCEEDS"
            print(f"  {field}: {max_len} chars (model limit: {max_allowed}) [{status}]")

        print("\nExceeding counts:")
        any_exceeds = False
        for field, count in exceed_counts.items():
            if count > 0:
                any_exceeds = True
                model_field = CSV_TO_MODEL_MAP.get(field)
                max_allowed = FIELD_MAX_LENGTHS.get(model_field, 999) if model_field else 999
                print(f"  {field}: {count:,} rows exceed model limit {max_allowed}")

        if not any_exceeds:
            print("  All fields within model limits")

        # Recommendations
        print("\nRecommendations:")
        for field, max_len in max_lengths.items():
            model_field = CSV_TO_MODEL_MAP.get(field)
            if model_field and model_field in FIELD_MAX_LENGTHS:
                max_allowed = FIELD_MAX_LENGTHS[model_field]
                if max_len > max_allowed:
                    print(f"  {field}: Need to increase model field '{model_field}' max_length from {max_allowed} to at least {max_len}")
                else:
                    print(f"  {field}: OK (max {max_len} <= limit {max_allowed})")

    except Exception as e:
        print(f"Error: {str(e)}", file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    main()