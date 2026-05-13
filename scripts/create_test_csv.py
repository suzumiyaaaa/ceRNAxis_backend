import csv
import os

# 测试数据目录（相对于项目根目录）
test_data_dir = os.path.join(os.path.dirname(__file__), '..', 'data')
os.makedirs(test_data_dir, exist_ok=True)

# CSV文件路径
csv_path = os.path.join(test_data_dir, "test_cerna_data.csv")

# 测试数据：包含规范要求的字段 miRNRNA、ceRNA、species、database、type
test_rows = [
    # miRNA, ceRNA, species, database, type, disease, binding_score, regulate_type, reference
    ["hsa-miR-21", "PTEN", "Human", "miRDB", "miRNA-mRNA", "Cancer", 85.5, "负向调控", "PMID:123456"],
    ["hsa-miR-34a", "CD44", "Human", "TargetScan", "miRNA-mRNA", "Cancer", 92.3, "负向调控", "PMID:234567"],
    ["hsa-miR-155", "SOCS1", "Human", "miRTarBase", "miRNA-mRNA", "Inflammation", 78.9, "负向调控", "PMID:345678"],
    ["hsa-miR-200c", "ZEB1", "Human", "RNAInter", "miRNA-mRNA", "Metastasis", 88.2, "负向调控", "PMID:456789"],
    ["hsa-miR-145", "MYC", "Human", "StarBase", "miRNA-mRNA", "Cancer", 76.4, "负向调控", "PMID:567890"],
    ["hsa-miR-17", "E2F1", "Human", "miRDB", "miRNA-mRNA", "Cell cycle", 81.7, "负向调控", "PMID:678901"],
    ["hsa-miR-29a", "DNMT3A", "Human", "TargetScan", "miRNA-lncRNA", "Epigenetics", 90.1, "负向调控", "PMID:789012"],
    ["hsa-miR-124", "CDK6", "Human", "miRTarBase", "miRNA-mRNA", "Neurodegeneration", 73.8, "负向调控", "PMID:890123"],
    ["hsa-miR-181a", "BCL2", "Human", "RNAInter", "miRNA-mRNA", "Apoptosis", 84.6, "负向调控", "PMID:901234"],
    ["hsa-miR-210", "ISCU", "Human", "StarBase", "miRNA-mRNA", "Hypoxia", 79.3, "负向调控", "PMID:012345"],
]

# 写入CSV文件
with open(csv_path, 'w', newline='', encoding='utf-8-sig') as f:
    # 规范要求的字段
    fieldnames = ['miRNA', 'ceRNA', 'species', 'database', 'type', 'disease', 'binding_score', 'regulate_type', 'reference']
    writer = csv.DictWriter(f, fieldnames=fieldnames)

    writer.writeheader()
    for row in test_rows:
        writer.writerow({
            'miRNA': row[0],
            'ceRNA': row[1],
            'species': row[2],
            'database': row[3],
            'type': row[4],
            'disease': row[5],
            'binding_score': row[6],
            'regulate_type': row[7],
            'reference': row[8],
        })

print("测试CSV文件已创建：" + csv_path)
print("  包含" + str(len(test_rows)) + "条测试数据")
print("  规范要求字段：miRNA, ceRNA, species, database, type")
print("  可选字段：disease, binding_score, regulate_type, reference")

# 打印前两行作为示例
print("\nCSV文件前2行示例：")
with open(csv_path, 'r', encoding='utf-8-sig') as f:
    for i, line in enumerate(f):
        if i < 3:  # 读取表头和前两行数据
            print("  " + line.strip())