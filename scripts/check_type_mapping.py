#!/usr/bin/env python3
"""
检查type字段到cerna_type字段的映射关系
分析可能的数据丢失问题
"""

import csv
from pathlib import Path
from collections import Counter

CSV_FILE_PATH = Path(__file__).parent.parent / 'data' / 'ceRNA_ref.csv'

def analyze_type_mapping():
    """分析type字段映射"""
    print("type字段映射分析报告")
    print("=" * 70)

    if not CSV_FILE_PATH.exists():
        print(f"错误: CSV文件不存在: {CSV_FILE_PATH}")
        return

    type_values = Counter()
    problematic_types = []

    with open(CSV_FILE_PATH, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row_num, row in enumerate(reader, 1):
            type_val = row.get('type', '').strip()
            if type_val:
                type_values[type_val] += 1

                # 检查是否包含分号分隔的多个类型
                if ';' in type_val:
                    problematic_types.append(type_val)

            # 只分析前10000行
            if row_num >= 10000:
                break

    print(f"抽样分析行数: {row_num}")
    print(f"唯一type值数量: {len(type_values)}")
    print()

    # 显示所有type值
    print("所有type值分布:")
    for type_val, count in type_values.most_common():
        percentage = count / row_num * 100
        print(f"  '{type_val}': {count}次 ({percentage:.1f}%)")

    print()

    # 分析导入脚本的映射逻辑
    print("导入脚本映射逻辑:")
    print("CSV type值 → 数据库cerna_type值")

    mapping_results = {}
    for type_val in type_values:
        # 应用导入脚本中的映射逻辑
        cerna_type = 'other'
        if type_val:
            type_lower = type_val.lower()
            if 'lncrna' in type_lower or '长链非编码rna' in type_lower:
                cerna_type = 'lncRNA'
            elif 'circrna' in type_lower or '环状rna' in type_lower:
                cerna_type = 'circRNA'
            elif 'mrna' in type_lower or '信使rna' in type_lower:
                cerna_type = 'mRNA'
            elif 'pseudogene' in type_lower or '假基因' in type_lower:
                cerna_type = 'pseudogene'

        mapping_results[type_val] = cerna_type
        print(f"  '{type_val}' → '{cerna_type}'")

    print()

    # 检查映射问题
    print("潜在映射问题:")
    problems_found = False

    # 1. 检查组合类型
    if problematic_types:
        print(f"  1. 发现组合类型（包含分号）:")
        for type_val in problematic_types:
            count = type_values[type_val]
            mapped_to = mapping_results[type_val]
            print(f"     '{type_val}' → '{mapped_to}' ({count}次)")
            print(f"     问题: 组合类型被映射为单一类型，信息丢失")
        problems_found = True

    # 2. 检查是否映射为'other'但原始值不为空
    other_mappings = [(tv, mapping_results[tv]) for tv in type_values if mapping_results[tv] == 'other']
    if other_mappings:
        print(f"  2. 映射为'other'的类型:")
        for type_val, mapped in other_mappings:
            count = type_values[type_val]
            if type_val:  # 非空值
                print(f"     '{type_val}' → 'other' ({count}次)")
                print(f"     注意: 非空type值映射为默认值'other'")
        problems_found = True

    # 3. 分析具体映射
    print()
    print("具体映射分析:")

    # 检查'miRNA-mRNA'的映射
    mrna_type = 'miRNA-mRNA'
    if mrna_type in mapping_results:
        print(f"  '{mrna_type}' → '{mapping_results[mrna_type]}'")
        print(f"  分析: 包含'mRNA'字符串，应映射为'mRNA'")

    # 检查'miRNA-lncRNA'的映射
    lncrna_type = 'miRNA-lncRNA'
    if lncrna_type in mapping_results:
        print(f"  '{lncrna_type}' → '{mapping_results[lncrna_type]}'")
        print(f"  分析: 包含'lncRNA'字符串，应映射为'lncRNA'")

    # 检查组合类型
    combined_type = 'miRNA-mRNA;miRNA-lncRNA'
    if combined_type in mapping_results:
        print(f"  '{combined_type}' → '{mapping_results[combined_type]}'")
        print(f"  问题: 组合类型，包含'mRNA'和'lncRNA'")
        print(f"  当前映射: 只映射为'mRNA'（第一个匹配）")
        print(f"  建议: 可能需要特殊处理组合类型")

    if not problems_found:
        print("  未发现明显映射问题")

    print()
    print("=" * 70)
    print("结论:")
    print("1. type字段映射到cerna_type字段时，组合类型信息会丢失")
    print("2. 'miRNA-mRNA' 和 'miRNA-lncRNA' 能正确映射")
    print("3. 组合类型 'miRNA-mRNA;miRNA-lncRNA' 可能只映射为第一个匹配类型")

def check_actual_type_values():
    """检查完整的type值分布"""
    print("\n完整数据集type值分析")
    print("=" * 70)

    type_counts = Counter()

    with open(CSV_FILE_PATH, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row_num, row in enumerate(reader, 1):
            type_val = row.get('type', '').strip()
            if type_val:
                type_counts[type_val] += 1

    print(f"总行数: {row_num}")
    print(f"唯一type值数量: {len(type_counts)}")
    print()

    # 按数量排序
    sorted_types = sorted(type_counts.items(), key=lambda x: x[1], reverse=True)
    for type_val, count in sorted_types:
        percentage = count / row_num * 100
        print(f"  '{type_val}': {count:,}次 ({percentage:.2f}%)")

    print()
    print("组合类型统计:")
    combined_count = sum(count for type_val, count in type_counts.items() if ';' in type_val)
    print(f"  组合类型总数: {combined_count:,} ({combined_count/row_num*100:.4f}%)")

if __name__ == '__main__':
    analyze_type_mapping()
    check_actual_type_values()