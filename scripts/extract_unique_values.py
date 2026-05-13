#!/usr/bin/env python3
"""
Script to extract unique values for species, database, and type from ceRNA_ref.csv
"""

import csv
import sys
from pathlib import Path

def main():
    # Path to the CSV file relative to this script
    csv_path = Path(__file__).parent.parent / 'data' / 'ceRNA_ref.csv'

    if not csv_path.exists():
        print(f"Error: CSV file not found at {csv_path}", file=sys.stderr)
        sys.exit(1)

    # Sets to store unique values
    species_set = set()
    database_set = set()
    type_set = set()
    row_count = 0

    try:
        with open(csv_path, 'r', encoding='utf-8') as f:
            # Read first line to get headers
            reader = csv.reader(f)
            headers = next(reader)

            # Find column indices for species, database, type
            # The CSV has first empty column, then miRNA, ceRNA, species, database, type
            try:
                species_idx = headers.index('species')
                database_idx = headers.index('database')
                type_idx = headers.index('type')
            except ValueError as e:
                print(f"Error: Could not find expected column: {e}", file=sys.stderr)
                print(f"Available columns: {headers}", file=sys.stderr)
                sys.exit(1)

            # Process rows
            for row_num, row in enumerate(reader, start=2):  # start at line 2 (1-based)
                row_count += 1
                if len(row) <= max(species_idx, database_idx, type_idx):
                    print(f"Warning: Row {row_num} has insufficient columns, skipping", file=sys.stderr)
                    continue

                species = row[species_idx].strip()
                database = row[database_idx].strip()
                type_val = row[type_idx].strip()

                if species:
                    species_set.add(species)
                if database:
                    database_set.add(database)
                if type_val:
                    type_set.add(type_val)

        # Define output file path
        output_path = Path(__file__).parent.parent / 'data' / 'unique_values_report.txt'

        # Write results to file and also print to console
        with open(output_path, 'w', encoding='utf-8') as out_file:
            # Write header with timestamp
            from datetime import datetime
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            out_file.write(f"Unique values report - Generated at {timestamp}\n")
            out_file.write(f"Source file: {csv_path}\n")
            out_file.write(f"Total rows processed: {row_count}\n")
            out_file.write("=" * 60 + "\n\n")

            # Species
            out_file.write("Unique values for 'species':\n")
            for val in sorted(species_set):
                out_file.write(f"  {val}\n")
            out_file.write(f"\nTotal unique species: {len(species_set)}\n\n")

            # Database
            out_file.write("Unique values for 'database':\n")
            for val in sorted(database_set):
                out_file.write(f"  {val}\n")
            out_file.write(f"\nTotal unique databases: {len(database_set)}\n\n")

            # Type
            out_file.write("Unique values for 'type':\n")
            for val in sorted(type_set):
                out_file.write(f"  {val}\n")
            out_file.write(f"\nTotal unique types: {len(type_set)}\n\n")

            out_file.write("=" * 60 + "\n")
            out_file.write(f"Report saved to: {output_path}\n")

        # Also print to console
        print("Unique values for 'species':")
        for val in sorted(species_set):
            print(f"  {val}")
        print(f"\nTotal unique species: {len(species_set)}\n")

        print("Unique values for 'database':")
        for val in sorted(database_set):
            print(f"  {val}")
        print(f"\nTotal unique databases: {len(database_set)}\n")

        print("Unique values for 'type':")
        for val in sorted(type_set):
            print(f"  {val}")
        print(f"\nTotal unique types: {len(type_set)}\n")

        print(f"\nTotal rows processed: {row_count}")
        print(f"Report saved to: {output_path}")

    except Exception as e:
        print(f"Error processing CSV: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    main()