#!/usr/bin/env python
"""
测试导入：只导入前10,000行
"""
import os
import csv
import sys
import django
from datetime import datetime

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cerna_project.settings')
django.setup()

from cerna_app.models import CERNAxis

CSV_FILE_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'ceRNA_ref.csv')
BATCH_SIZE = 1000
MAX_ROWS = 10000

FIELD_MAX_LENGTHS = {
    'mirna': 200,
    'cerna': 200,
    'species': 100,
    'database': 200,
    'cerna_type': 30,
    'disease': 100,
    'reference': 200,
}

def truncate_field(value, field_name, max_length):
    if len(value) > max_length:
        truncated = value[:max_length]
        print(f"[WARNING] 字段 {field_name} 长度超过限制: {len(value)} > {max_length}, 已截断: '{truncated}'")
        return truncated
    return value

def map_data(row):
    mirna = row.get('miRNA', '').strip()
    cerna = row.get('ceRNA', '').strip()
    species = row.get('species', '').strip()
    database = row.get('database', '').strip()
    type_ = row.get('type', '').strip()

    if not mirna or not cerna:
        return None

    species_mapped = 'Human' if species == 'Homo sapiens' else species

    cerna_type = 'other'
    if type_:
        type_lower = type_.lower()
        if 'lncrna' in type_lower or '长链非编码rna' in type_lower:
            cerna_type = 'lncRNA'
        elif 'circrna' in type_lower or '环状rna' in type_lower:
            cerna_type = 'circRNA'
        elif 'mrna' in type_lower or '信使rna' in type_lower:
            cerna_type = 'mRNA'
        elif 'pseudogene' in type_lower or '假基因' in type_lower:
            cerna_type = 'pseudogene'

    mirna = truncate_field(mirna, 'mirna', FIELD_MAX_LENGTHS['mirna'])
    cerna = truncate_field(cerna, 'cerna', FIELD_MAX_LENGTHS['cerna'])
    species_mapped = truncate_field(species_mapped, 'species', FIELD_MAX_LENGTHS['species'])
    database = truncate_field(database, 'database', FIELD_MAX_LENGTHS['database'])
    cerna_type = truncate_field(cerna_type, 'cerna_type', FIELD_MAX_LENGTHS['cerna_type'])

    return CERNAxis(
        mirna=mirna,
        cerna=cerna,
        species=species_mapped,
        database=database,
        cerna_type=cerna_type,
        disease=None,
        binding_score=None,
        regulate_type='unknown',
        reference=database if database else 'Unknown'
    )

def main():
    print("[TEST] 测试导入前10,000行数据")
    print(f"CSV文件: {CSV_FILE_PATH}")

    # 清空测试数据
    CERNAxis.objects.all().delete()
    print("[TEST] 已清空测试数据")

    total_rows = 0
    success_rows = 0
    fail_rows = 0
    batch_data = []

    try:
        with open(CSV_FILE_PATH, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)

            for row in reader:
                total_rows += 1

                if total_rows % 1000 == 0:
                    print(f"[TEST] 已读取 {total_rows} 行...")

                model_data = map_data(row)
                if model_data:
                    batch_data.append(model_data)
                else:
                    fail_rows += 1

                if len(batch_data) >= BATCH_SIZE:
                    CERNAxis.objects.bulk_create(batch_data, batch_size=BATCH_SIZE)
                    success_rows += len(batch_data)
                    batch_data = []

                if total_rows >= MAX_ROWS:
                    break

        if batch_data:
            CERNAxis.objects.bulk_create(batch_data, batch_size=len(batch_data))
            success_rows += len(batch_data)

        print(f"\n[TEST] 测试导入完成")
        print(f"总读取行数: {total_rows}")
        print(f"成功导入: {success_rows}")
        print(f"失败/跳过: {fail_rows}")
        print(f"数据库记录数: {CERNAxis.objects.count()}")

    except Exception as e:
        print(f"[ERROR] 测试导入失败: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()