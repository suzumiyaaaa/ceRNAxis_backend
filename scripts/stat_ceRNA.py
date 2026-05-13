#!/usr/bin/env python3
"""
统计 ceRNA_ref.csv 中 species、database、type 各属性的记录数。
database 和 type 的统计中，组合值（分号分隔）会被拆分，每个单独值都会计入。
例如 "RNAInter;ENCORI" 这条记录会同时计入 RNAInter 和 ENCORI。
"""

import csv
import os
from collections import Counter
from datetime import datetime

DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')
CSV_PATH = os.path.join(DATA_DIR, 'ceRNA_ref.csv')
OUTPUT_PATH = os.path.join(DATA_DIR, 'statistics_report.txt')


def main():
    species_counter = Counter()
    db_counter = Counter()
    type_counter = Counter()
    total = 0

    with open(CSV_PATH, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            total += 1
            if total % 1000000 == 0:
                print(f"  已处理 {total:,} 行...")

            species = row.get('species', '').strip()
            database = row.get('database', '').strip()
            cetype = row.get('type', '').strip()

            # species: 直接计数
            if species:
                species_counter[species] += 1

            # database: 分号拆分后逐个计数（包含组合值）
            if database:
                for db in database.split(';'):
                    db = db.strip()
                    if db:
                        db_counter[db] += 1

            # type: 分号拆分后逐个计数（包含组合值）
            if cetype:
                for t in cetype.split(';'):
                    t = t.strip()
                    if t:
                        type_counter[t] += 1

    print(f"  总计 {total:,} 行处理完成\n")

    # 输出报告
    lines = []
    lines.append(f"Statistics Report - Generated at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"Source file: {CSV_PATH}")
    lines.append(f"Total rows processed: {total:,}")
    lines.append("=" * 60)

    # Species
    lines.append("")
    lines.append("[1] Species statistics:")
    lines.append("-" * 40)
    for name, count in species_counter.most_common():
        lines.append(f"  {name}: {count:,}")
    lines.append(f"  (Homo sapiens: {species_counter.get('Homo sapiens', 0):,})")

    # Database
    lines.append("")
    lines.append("[2] Database statistics (per-source, split on ';'):")
    lines.append("-" * 40)
    for name, count in db_counter.most_common():
        pct = count / total * 100
        lines.append(f"  {name}: {count:,} ({pct:.1f}%)")

    # Type
    lines.append("")
    lines.append("[3] Type statistics (per-type, split on ';'):")
    lines.append("-" * 40)
    for name, count in type_counter.most_common():
        pct = count / total * 100
        lines.append(f"  {name}: {count:,} ({pct:.1f}%)")

    lines.append("")
    lines.append("=" * 60)
    lines.append("Note: Database and Type counts are split on ';'.")
    lines.append("A record with 'RNAInter;ENCORI' counts toward both RNAInter and ENCORI.")
    lines.append(f"Report saved to: {OUTPUT_PATH}")

    report = '\n'.join(lines)
    with open(OUTPUT_PATH, 'w', encoding='utf-8') as f:
        f.write(report)

    print(report)


if __name__ == '__main__':
    main()
