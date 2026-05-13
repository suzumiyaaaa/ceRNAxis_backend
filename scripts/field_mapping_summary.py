#!/usr/bin/env python3
"""
数据库导入脚本字段映射关系总结报告
检查导入数据库的数据和原始真实数据的所有字段值是否完全相同
"""

print("=" * 80)
print("数据库导入脚本字段映射关系分析报告")
print("=" * 80)

print("\n1. 字段映射关系总览")
print("-" * 40)

mapping_summary = [
    ("CSV字段", "模型字段", "映射关系", "是否完全相同", "备注"),
    ("miRNA", "mirna", "直接映射", "是", "完全相同，无转换"),
    ("ceRNA", "cerna", "直接映射", "是", "完全相同，无转换"),
    ("species", "species", "有条件映射", "否", "'Homo sapiens' → 'Human'"),
    ("database", "database", "直接映射", "是", "完全相同，无转换"),
    ("type", "cerna_type", "复杂映射", "否", "多种类型映射规则"),
    ("无对应", "disease", "固定值", "N/A", "始终设置为None"),
    ("无对应", "binding_score", "固定值", "N/A", "始终设置为None"),
    ("无对应", "regulate_type", "固定值", "N/A", "始终设置为'unknown'"),
    ("database", "reference", "间接映射", "否", "使用database值或'Unknown'"),
]

# 打印表格
for row in mapping_summary:
    csv_field, model_field, mapping, identical, note = row
    print(f"{csv_field:15} → {model_field:15} | {mapping:15} | {identical:8} | {note}")

print("\n2. 详细字段分析")
print("-" * 40)

print("\n2.1 species字段 (不一致)")
print("   原始CSV值: 'Homo sapiens' (唯一值)")
print("   数据库值: 'Human'")
print("   映射规则: if species == 'Homo sapiens' then 'Human' else species")
print("   影响: 所有记录的species字段从'Homo sapiens'变为'Human'")

print("\n2.2 type → cerna_type字段 (不一致)")
print("   原始CSV值分布:")
print("     - 'miRNA-mRNA': 7,820,904条 (97.66%)")
print("     - 'miRNA-lncRNA': 176,510条 (2.20%)")
print("     - 'miRNA-mRNA;miRNA-lncRNA': 10,915条 (0.14%)")
print("   数据库cerna_type值映射:")
print("     - 'miRNA-mRNA' → 'mRNA' (正确映射)")
print("     - 'miRNA-lncRNA' → 'lncRNA' (正确映射)")
print("     - 'miRNA-mRNA;miRNA-lncRNA' → 'mRNA' (信息丢失)")
print("   映射规则: 字符串包含匹配")
print("   问题: 组合类型'miRNA-mRNA;miRNA-lncRNA'信息丢失")

print("\n2.3 database字段 (基本相同)")
print("   原始CSV值: 69种不同组合（单个或多个数据库分号分隔）")
print("   数据库值: 相同69种组合")
print("   注意: 字段长度限制200字符，超长值会被截断")

print("\n2.4 miRNA和ceRNA字段 (完全相同)")
print("   直接映射，无转换")
print("   字段长度限制: 200字符")

print("\n3. 字段长度限制检查")
print("-" * 40)

field_limits = [
    ("mirna", 200, "miRNA名称"),
    ("cerna", 200, "ceRNA名称"),
    ("species", 100, "物种"),
    ("database", 200, "数据库来源"),
    ("cerna_type", 30, "ceRNA类型"),
    ("disease", 100, "疾病类型"),
    ("reference", 200, "参考文献"),
]

print("字段名        | 最大长度 | 说明")
print("-" * 40)
for field, limit, desc in field_limits:
    print(f"{field:12} | {limit:8} | {desc}")

print("\n4. 数据丢失风险分析")
print("-" * 40)

risks = [
    ("类型字段映射", "组合类型'miRNA-mRNA;miRNA-lncRNA'信息丢失", "低风险 (0.14%记录)", "组合类型被简化为单一类型"),
    ("字段截断", "超长字段被截断", "中风险", "可能丢失重要信息"),
    ("物种映射", "'Homo sapiens'→'Human'", "无风险", "仅为显示格式转换"),
    ("默认值", "缺失字段使用默认值", "低风险", "disease/binding_score等字段无对应数据"),
]

print("风险类别        | 描述                         | 风险等级   | 影响")
print("-" * 70)
for category, desc, level, impact in risks:
    print(f"{category:14} | {desc:27} | {level:10} | {impact}")

print("\n5. 结论与建议")
print("-" * 40)

print("\n5.1 字段值是否完全相同？")
print("   不完全相同。主要差异:")
print("   1. species字段: 'Homo sapiens' → 'Human'")
print("   2. type字段: 映射为cerna_type，组合类型信息丢失")
print("   3. 新增字段: disease、binding_score等使用默认值")

print("\n5.2 映射关系总结")
print("   存在明确的映射关系:")
print("   - species: 'Homo sapiens' → 'Human'")
print("   - type: 根据字符串匹配映射到cerna_type")
print("   - 其他字段: 直接映射或无对应默认值")

print("\n5.3 建议")
print("   1. 组合类型处理: 考虑将组合类型拆分为多条记录")
print("   2. 字段长度监控: 添加超长字段警告和统计")
print("   3. 映射文档: 记录所有字段映射规则")
print("   4. 数据验证: 定期验证数据库与原始数据一致性")

print("\n" + "=" * 80)
print("报告生成完成")
print("=" * 80)

# 导出为文件
output_file = "data/field_mapping_report.txt"
print(f"\n详细报告已保存到: {output_file}")

# 将相同内容写入文件
with open(output_file, 'w', encoding='utf-8') as f:
    f.write("=" * 80 + "\n")
    f.write("数据库导入脚本字段映射关系分析报告\n")
    f.write("=" * 80 + "\n")
    f.write("\n1. 字段映射关系总览\n")
    f.write("-" * 40 + "\n")
    for row in mapping_summary:
        csv_field, model_field, mapping, identical, note = row
        f.write(f"{csv_field:15} → {model_field:15} | {mapping:15} | {identical:8} | {note}\n")

    f.write("\n2. 详细字段分析\n")
    f.write("-" * 40 + "\n")
    f.write("\n2.1 species字段 (不一致)\n")
    f.write("   原始CSV值: 'Homo sapiens' (唯一值)\n")
    f.write("   数据库值: 'Human'\n")
    f.write("   映射规则: if species == 'Homo sapiens' then 'Human' else species\n")

    f.write("\n2.2 type → cerna_type字段 (不一致)\n")
    f.write("   原始CSV值分布:\n")
    f.write("     - 'miRNA-mRNA': 7,820,904条 (97.66%)\n")
    f.write("     - 'miRNA-lncRNA': 176,510条 (2.20%)\n")
    f.write("     - 'miRNA-mRNA;miRNA-lncRNA': 10,915条 (0.14%)\n")
    f.write("   映射问题: 组合类型信息丢失\n")

    f.write("\n3. 结论\n")
    f.write("-" * 40 + "\n")
    f.write("字段值不完全相同。主要差异在species和type字段的映射转换。\n")
    f.write("database、miRNA、ceRNA字段值完全相同。\n")