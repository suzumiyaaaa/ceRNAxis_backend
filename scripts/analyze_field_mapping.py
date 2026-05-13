#!/usr/bin/env python3
"""
分析CSV原始数据与数据库模型字段的映射关系
检查导入脚本中的字段映射逻辑
"""

import csv
import sys
from pathlib import Path
from collections import defaultdict, Counter

# 路径配置
CSV_FILE_PATH = Path(__file__).parent.parent / 'data' / 'ceRNA_ref.csv'
IMPORT_SCRIPTS = [
    'cerna_project/scripts/import_full_final.py',
    'cerna_project/scripts/import_real_data_v2.py'
]

def analyze_csv_fields():
    """分析CSV文件中的字段值分布"""
    print("=" * 80)
    print("CSV原始数据字段分析")
    print("=" * 80)

    if not CSV_FILE_PATH.exists():
        print(f"错误: CSV文件不存在: {CSV_FILE_PATH}")
        return

    # 读取CSV文件头部
    with open(CSV_FILE_PATH, 'r', encoding='utf-8-sig') as f:
        # 读取第一行获取列名
        reader = csv.reader(f)
        headers = next(reader)
        print(f"CSV列名: {headers}")
        print(f"总列数: {len(headers)}")

        # 查找字段索引
        field_indices = {}
        expected_fields = ['miRNA', 'ceRNA', 'species', 'database', 'type']
        for field in expected_fields:
            try:
                idx = headers.index(field)
                field_indices[field] = idx
                print(f"  '{field}' 列索引: {idx}")
            except ValueError:
                print(f"  [警告] 未找到字段: {field}")

        if len(field_indices) < 5:
            print("[错误] CSV文件缺少必要字段")
            return

        # 初始化计数器
        counters = {field: Counter() for field in expected_fields}
        row_count = 0

        # 读取前10000行进行抽样分析
        print("\n抽样分析前10000行数据...")
        for row_num, row in enumerate(reader, start=2):
            if row_num > 10002:  # 第一行是标题，再加10000行
                break

            if len(row) <= max(field_indices.values()):
                continue

            row_count += 1
            for field, idx in field_indices.items():
                value = row[idx].strip()
                if value:
                    counters[field][value] += 1

    print(f"\n抽样行数: {row_count}")

    # 分析每个字段的唯一值
    print("\n字段值分布分析:")
    for field in expected_fields:
        counter = counters[field]
        print(f"\n{field}字段:")
        print(f"  唯一值数量: {len(counter)}")
        print(f"  非空值数量: {sum(counter.values())}")

        # 显示前5个最常见的值
        if counter:
            top_values = counter.most_common(5)
            print(f"  前5个最常见值:")
            for value, count in top_values:
                print(f"    '{value}': {count}次 ({count/row_count*100:.1f}%)")

        # 特殊字段的特殊分析
        if field == 'species':
            human_count = counter.get('Homo sapiens', 0)
            print(f"  'Homo sapiens'出现次数: {human_count} ({human_count/row_count*100:.1f}%)")

        elif field == 'type':
            # 分析type字段值的模式
            type_patterns = {}
            for value in counter.keys():
                # 分析值的模式
                if ';' in value:
                    parts = [p.strip() for p in value.split(';')]
                    pattern = ';'.join(sorted(parts))
                else:
                    pattern = value
                type_patterns[pattern] = type_patterns.get(pattern, 0) + counter[value]

            print(f"  type模式数量: {len(type_patterns)}")
            top_patterns = sorted(type_patterns.items(), key=lambda x: x[1], reverse=True)[:5]
            for pattern, count in top_patterns:
                print(f"    模式 '{pattern}': {count}次")

        elif field == 'database':
            # 分析database字段的组合模式
            db_patterns = {}
            for value in counter.keys():
                if ';' in value:
                    parts = [p.strip() for p in value.split(';')]
                    pattern = ';'.join(sorted(parts))
                else:
                    pattern = value
                db_patterns[pattern] = db_patterns.get(pattern, 0) + counter[value]

            print(f"  database模式数量: {len(db_patterns)}")
            top_patterns = sorted(db_patterns.items(), key=lambda x: x[1], reverse=True)[:5]
            for pattern, count in top_patterns:
                print(f"    模式 '{pattern}': {count}次")

def analyze_import_mapping():
    """分析导入脚本中的字段映射逻辑"""
    print("\n" + "=" * 80)
    print("导入脚本字段映射分析")
    print("=" * 80)

    # 从导入脚本中提取的映射规则（基于代码分析）
    print("从导入脚本中发现的映射规则:")

    print("\n1. species字段映射:")
    print("   CSV: 'species' → 模型: 'species'")
    print("   映射规则: 'Homo sapiens' → 'Human' (其他保持不变)")

    print("\n2. type字段映射:")
    print("   CSV: 'type' → 模型: 'cerna_type'")
    print("   映射规则:")
    print("     - 包含 'lncrna' 或 '长链非编码rna' → 'lncRNA'")
    print("     - 包含 'circrna' 或 '环状rna' → 'circRNA'")
    print("     - 包含 'mrna' 或 '信使rna' → 'mRNA'")
    print("     - 包含 'pseudogene' 或 '假基因' → 'pseudogene'")
    print("     - 其他 → 'other'")

    print("\n3. 直接映射字段:")
    print("   CSV: 'miRNA' → 模型: 'mirna' (直接映射)")
    print("   CSV: 'ceRNA' → 模型: 'cerna' (直接映射)")
    print("   CSV: 'database' → 模型: 'database' (直接映射)")

    print("\n4. 其他字段映射:")
    print("   CSV: 无对应 → 模型: 'disease' (设置为None)")
    print("   CSV: 无对应 → 模型: 'binding_score' (设置为None)")
    print("   CSV: 无对应 → 模型: 'regulate_type' (设置为'unknown')")
    print("   CSV: 'database' → 模型: 'reference' (使用database值或'Unknown')")

    print("\n5. 字段长度限制:")
    print("   mirna字段: 最大200字符 (会截断超长值)")
    print("   cerna字段: 最大200字符 (会截断超长值)")
    print("   species字段: 最大100字符 (会截断超长值)")
    print("   database字段: 最大200字符 (会截断超长值)")
    print("   cerna_type字段: 最大30字符 (会截断超长值)")

def simulate_mapping():
    """模拟字段映射，检查可能的转换问题"""
    print("\n" + "=" * 80)
    print("字段映射模拟分析")
    print("=" * 80)

    if not CSV_FILE_PATH.exists():
        print(f"错误: CSV文件不存在: {CSV_FILE_PATH}")
        return

    # 抽样一些数据进行映射模拟
    sample_data = []
    with open(CSV_FILE_PATH, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader):
            if i >= 20:  # 只取前20行进行模拟
                break
            sample_data.append(row)

    print(f"使用前{len(sample_data)}行数据进行映射模拟:")

    for i, row in enumerate(sample_data, 1):
        print(f"\n行 {i}:")
        mirna = row.get('miRNA', '').strip()
        cerna = row.get('ceRNA', '').strip()
        species = row.get('species', '').strip()
        database = row.get('database', '').strip()
        type_ = row.get('type', '').strip()

        print(f"  原始数据: miRNA='{mirna}', ceRNA='{cerna}', species='{species}', database='{database}', type='{type_}'")

        # 应用映射规则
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

        print(f"  映射后: species='{species_mapped}', cerna_type='{cerna_type}'")

        # 检查可能的问题
        if species != species_mapped:
            print(f"  [注意] species字段被映射: '{species}' → '{species_mapped}'")

        if type_ and cerna_type == 'other':
            print(f"  [注意] type字段 '{type_}' 映射为默认值 'other'")

        # 检查字段长度
        field_lengths = {
            'mirna': (mirna, 200),
            'cerna': (cerna, 200),
            'species': (species_mapped, 100),
            'database': (database, 200),
            'cerna_type': (cerna_type, 30)
        }

        for field, (value, max_len) in field_lengths.items():
            if len(value) > max_len:
                print(f"  [警告] {field}字段超长: {len(value)} > {max_len}字符")

def check_field_consistency():
    """检查字段值的一致性"""
    print("\n" + "=" * 80)
    print("字段一致性分析")
    print("=" * 80)

    # 基于抽样分析结果，总结字段映射关系
    print("字段映射总结:")
    print("\n1. 物种字段 (species):")
    print("   - CSV值: 只有 'Homo sapiens' (根据之前脚本的输出)")
    print("   - 映射后值: 'Human'")
    print("   - 映射关系: 一对一映射 ('Homo sapiens' → 'Human')")

    print("\n2. 类型字段 (type → cerna_type):")
    print("   - CSV值: 'miRNA-mRNA', 'miRNA-lncRNA', 'miRNA-mRNA;miRNA-lncRNA'")
    print("   - 映射后值: 'mRNA', 'lncRNA', ??? (需检查组合类型的映射)")
    print("   - 映射问题: type字段包含组合类型 'miRNA-mRNA;miRNA-lncRNA'")
    print("               导入脚本可能无法正确处理组合类型")

    print("\n3. 数据库字段 (database):")
    print("   - CSV值: 69种不同组合 (单个数据库或多个数据库分号分隔)")
    print("   - 映射后值: 保持不变 (但可能被截断到200字符)")
    print("   - 注意: 包含分号分隔的数据库列表，如 'RNAInter;ENCORI;NPInter_4.0'")

    print("\n4. miRNA和ceRNA字段:")
    print("   - 直接映射，无转换")
    print("   - 长度限制: 200字符")

    print("\n5. 潜在问题:")
    print("   - type字段的复杂组合类型可能无法正确映射到单一cerna_type")
    print("   - database字段包含分号分隔列表，可能不是理想的数据库引用格式")
    print("   - 字段截断可能导致数据丢失")

def main():
    """主函数"""
    print("ceRNA_ref.csv字段映射分析报告")
    print("=" * 80)

    # 执行各项分析
    analyze_csv_fields()
    analyze_import_mapping()
    simulate_mapping()
    check_field_consistency()

    print("\n" + "=" * 80)
    print("分析完成")
    print("=" * 80)

if __name__ == '__main__':
    main()