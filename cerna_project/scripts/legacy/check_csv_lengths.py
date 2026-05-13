#!/usr/bin/env python
"""
检查CSV文件中字段的最大长度
"""
import csv
import os

# CSV文件路径
CSV_FILE_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'ceRNA_ref.csv')

def check_field_lengths():
    """检查CSV文件中各字段的最大长度"""
    print("检查CSV字段长度...")
    print(f"CSV文件: {CSV_FILE_PATH}")

    # 最大长度统计
    max_lengths = {
        'miRNA': 0,
        'ceRNA': 0,
        'species': 0,
        'database': 0,
        'type': 0
    }

    # 样本记录
    sample_records = []

    try:
        with open(CSV_FILE_PATH, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            total_rows = 0

            for i, row in enumerate(reader):
                total_rows += 1

                # 检查每个字段的长度
                for field in max_lengths.keys():
                    value = row.get(field, '').strip()
                    length = len(value)
                    if length > max_lengths[field]:
                        max_lengths[field] = length
                        # 如果长度超过50，记录样本
                        if length > 50 and field in ['miRNA', 'ceRNA'] and len(sample_records) < 5:
                            sample_records.append((field, value, length))

                # 只检查前100,000行以加快速度
                if total_rows >= 100000:
                    break

                # 每10,000行显示进度
                if total_rows % 10000 == 0:
                    print(f"  已检查 {total_rows:,} 行...")

        print(f"\n检查完成 (共检查 {total_rows:,} 行)")
        print("\n字段最大长度统计:")
        for field, max_len in max_lengths.items():
            status = "⚠️ 超过50字符" if max_len > 50 else "✓ 正常"
            print(f"  {field}: {max_len} 字符 {status}")

        if sample_records:
            print("\n超长字段样本 (长度>50):")
            for field, value, length in sample_records:
                print(f"  {field}: '{value}' ({length}字符)")

        # 建议
        print("\n建议:")
        for field, max_len in max_lengths.items():
            if max_len > 50:
                recommended = max_len + 20  # 加一些缓冲
                print(f"  {field}字段建议长度: {recommended} (当前最大: {max_len})")
            else:
                print(f"  {field}字段当前长度合适 (最大: {max_len})")

    except Exception as e:
        print(f"错误: {str(e)}")

if __name__ == '__main__':
    check_field_lengths()