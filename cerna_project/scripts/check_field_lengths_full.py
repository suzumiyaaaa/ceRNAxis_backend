#!/usr/bin/env python
"""
检查CSV文件中字段的最大长度（完整检查）
"""
import csv
import os
import sys

# CSV文件路径
CSV_FILE_PATH = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'ceRNA_ref.csv')

# 模型字段最大长度（从models.py获取）
FIELD_MAX_LENGTHS = {
    'mirna': 200,
    'cerna': 200,
    'species': 100,
    'database': 200,
    'cerna_type': 20,
    'disease': 100,
    'reference': 200,
}

# CSV字段到模型字段的映射
CSV_TO_MODEL_MAP = {
    'miRNA': 'mirna',
    'ceRNA': 'cerna',
    'species': 'species',
    'database': 'database',
    'type': 'cerna_type',
}

def check_field_lengths():
    """检查CSV文件中各字段的最大长度"""
    print("检查CSV字段长度（完整检查）...")
    print(f"CSV文件: {CSV_FILE_PATH}")
    print("模型字段最大长度:", FIELD_MAX_LENGTHS)
    print()

    # 最大长度统计
    max_lengths = {
        'miRNA': 0,
        'ceRNA': 0,
        'species': 0,
        'database': 0,
        'type': 0
    }

    # 超长记录统计（超过模型限制）
    exceed_records = {field: [] for field in max_lengths.keys()}
    total_rows = 0
    exceed_count = 0

    try:
        with open(CSV_FILE_PATH, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)

            for row in reader:
                total_rows += 1

                # 检查每个字段的长度
                for csv_field in max_lengths.keys():
                    value = row.get(csv_field, '').strip()
                    length = len(value)
                    if length > max_lengths[csv_field]:
                        max_lengths[csv_field] = length

                    # 检查是否超过模型限制
                    model_field = CSV_TO_MODEL_MAP.get(csv_field)
                    if model_field and model_field in FIELD_MAX_LENGTHS:
                        max_allowed = FIELD_MAX_LENGTHS[model_field]
                        if length > max_allowed:
                            exceed_count += 1
                            if len(exceed_records[csv_field]) < 3:  # 每个字段最多记录3条
                                exceed_records[csv_field].append((value, length, max_allowed))

                # 每10万行显示进度
                if total_rows % 100000 == 0:
                    print(f"  已检查 {total_rows:,} 行...")

        print(f"\n检查完成 (共检查 {total_rows:,} 行)")
        print("\n字段最大长度统计:")
        for field, max_len in max_lengths.items():
            model_field = CSV_TO_MODEL_MAP.get(field)
            max_allowed = FIELD_MAX_LENGTHS.get(model_field, 999) if model_field else 999
            status = "✓ 正常" if max_len <= max_allowed else f"⚠️ 超过模型限制 ({max_allowed})"
            print(f"  {field}: {max_len} 字符 {status}")

        if exceed_count > 0:
            print(f"\n⚠️ 警告：发现 {exceed_count} 条记录超过模型字段长度限制")
            for field, records in exceed_records.items():
                if records:
                    model_field = CSV_TO_MODEL_MAP.get(field)
                    max_allowed = FIELD_MAX_LENGTHS.get(model_field, 999) if model_field else 999
                    print(f"\n  {field} 字段 (模型限制: {max_allowed}):")
                    for value, length, allowed in records[:3]:
                        print(f"    '{value}' ({length}字符)")
        else:
            print("\n✓ 所有字段长度都在模型限制范围内")

        # 建议
        print("\n建议:")
        for field, max_len in max_lengths.items():
            model_field = CSV_TO_MODEL_MAP.get(field)
            if model_field and model_field in FIELD_MAX_LENGTHS:
                max_allowed = FIELD_MAX_LENGTHS[model_field]
                if max_len > max_allowed:
                    recommended = max_len + 20  # 加一些缓冲
                    print(f"  {field}字段需要扩展模型限制: 当前最大{max_len} > 模型限制{max_allowed}")
                    print(f"    建议将 {model_field} 字段的 max_length 增加到 {recommended}")
                else:
                    print(f"  {field}字段长度合适 (最大: {max_len}, 模型限制: {max_allowed})")

    except Exception as e:
        print(f"错误: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    check_field_lengths()