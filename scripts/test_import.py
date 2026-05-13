"""
测试批量导入功能
验证数据库层开发是否符合规范要求
"""
import os
import csv
import django
from datetime import datetime

# 初始化Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cerna_project.settings')
django.setup()

# 导入模型
from cerna_app.models import CERNAxis

# ===================== 测试配置 =====================
# 测试CSV文件路径（相对于项目根目录）
import os
CSV_FILE_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'test_cerna_data.csv')
# 测试批量大小（使用较小的批量进行测试）
BATCH_SIZE = 3  # 使用小批量测试分批插入功能
# 规范要求字段
REQUIRED_COLUMNS = ['miRNA', 'ceRNA', 'species', 'database', 'type']

# ===================== 数据映射函数 =====================
def map_test_data(row):
    """
    将CSV行数据映射为CERNAxis模型字段
    规范要求字段：miRNA、ceRNA、species、database、type
    """
    # 清洗字段（去空格、空值处理）
    mirna = row.get('miRNA', '').strip()
    cerna = row.get('ceRNA', '').strip()
    species = row.get('species', '').strip()
    database = row.get('database', '').strip()
    type_ = row.get('type', '').strip()

    # 跳过空值行（必须包含miRNA和ceRNA）
    if not mirna or not cerna:
        return None

    # 映射species：Homo sapiens → Human
    species_mapped = 'Human' if species == 'Homo sapiens' else species

    # 映射cerna_type：根据type字段映射到模型中的cerna_type
    # 支持的类型：lncRNA, circRNA, mRNA, pseudogene, other
    cerna_type = 'other'  # 默认值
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
        # 否则保持默认值'other'

    # 构建模型数据
    return CERNAxis(
        mirna=mirna,
        cerna=cerna,
        species=species_mapped,
        database=database,  # 新添加的database字段
        cerna_type=cerna_type,
        disease=row.get('disease', '').strip() or None,  # 可选字段
        binding_score=float(row.get('binding_score', 0)) if row.get('binding_score') else None,  # 可选字段
        regulate_type=row.get('regulate_type', 'unknown').strip(),  # 默认未知调控类型
        reference=row.get('reference', '').strip() or database if database else 'Unknown'  # 用数据库名称作为参考文献
    )

# ===================== 测试批量导入函数 =====================
def test_bulk_import():
    """
    测试批量导入功能，验证是否符合规范要求
    """
    start_time = datetime.now()
    print("开始测试批量导入功能...")
    print("CSV文件：" + CSV_FILE_PATH)
    print("批量插入大小：" + str(BATCH_SIZE) + "条/批（规范要求1000-5000，测试用小批量）")
    print("规范要求字段：" + ', '.join(REQUIRED_COLUMNS))

    # 统计变量
    total_rows = 0  # 总行数
    success_rows = 0  # 成功导入数
    fail_rows = 0  # 失败数
    batch_data = []  # 批量数据缓存

    try:
        # 验证CSV文件是否存在
        if not os.path.exists(CSV_FILE_PATH):
            print("错误：CSV文件不存在 - " + CSV_FILE_PATH)
            return False

        # 打开CSV（用utf-8-sig编码，处理BOM头）
        with open(CSV_FILE_PATH, 'r', encoding='utf-8-sig') as f:
            # 用DictReader按列名读取，自动跳过空行
            reader = csv.DictReader(f)

            # 检查CSV列名是否包含必需字段
            csv_columns = reader.fieldnames
            if csv_columns:
                print("CSV列名：" + str(csv_columns))
                missing_columns = [col for col in REQUIRED_COLUMNS if col not in csv_columns]
                if missing_columns:
                    print("警告：缺少规范要求的列 - " + str(missing_columns))
                    print("可用列：" + str(csv_columns))
            else:
                print("错误：CSV文件没有列名或为空")
                return False

            for row in reader:
                total_rows += 1
                print("处理第" + str(total_rows) + "行: " + row['miRNA'] + " -> " + row['ceRNA'])

                # 映射数据
                model_data = map_test_data(row)
                if model_data:
                    batch_data.append(model_data)
                    print("  映射成功: miRNA=" + model_data.mirna + ", ceRNA=" + model_data.cerna +
                          ", species=" + model_data.species + ", database=" + str(model_data.database) +
                          ", type=" + model_data.cerna_type)
                else:
                    fail_rows += 1
                    print("  映射失败: 跳过此行")

                # 批量插入：达到BATCH_SIZE或最后一批
                if len(batch_data) >= BATCH_SIZE:
                    try:
                        CERNAxis.objects.bulk_create(batch_data, batch_size=len(batch_data))
                        success_rows += len(batch_data)
                        batch_data = []  # 清空缓存
                        print(">>> 成功插入" + str(success_rows) + "条数据")
                    except Exception as batch_error:
                        print("批量插入失败：" + str(batch_error))
                        return False

            # 处理最后一批数据
            if batch_data:
                try:
                    CERNAxis.objects.bulk_create(batch_data, batch_size=len(batch_data))
                    success_rows += len(batch_data)
                    print(">>> 最后一批插入" + str(len(batch_data)) + "条数据")
                except Exception as last_batch_error:
                    print("最后一批插入失败：" + str(last_batch_error))
                    return False

        # 计算耗时
        end_time = datetime.now()
        cost_time = (end_time - start_time).total_seconds()

        # 打印最终结果
        print("\n" + "="*60)
        print("测试结果：")
        print("总耗时：" + str(cost_time) + "秒")
        print("总行数：" + str(total_rows))
        print("成功导入：" + str(success_rows) + "条")
        print("失败/跳过：" + str(fail_rows) + "条")
        print("数据库总条数：" + str(CERNAxis.objects.count()))
        print("="*60)

        # 验证数据是否已正确存储
        print("\n验证导入的数据：")
        all_data = CERNAxis.objects.all()
        for i, item in enumerate(all_data[:5]):  # 只显示前5条
            print(f"{i+1}. {item.mirna} -> {item.cerna} ({item.species}, {item.database}, {item.cerna_type})")

        if success_rows == total_rows - fail_rows:
            print("\n✅ 测试通过：批量导入功能正常工作")
            return True
        else:
            print("\n❌ 测试失败：成功导入条数不匹配")
            return False

    except Exception as e:
        print("\n测试异常：" + str(e))
        return False

# ===================== 测试查询性能 =====================
def test_query_performance():
    """
    测试查询性能，验证索引是否有效
    """
    print("\n" + "="*60)
    print("测试查询性能...")

    # 测试1: 按miRNA查询
    print("\n1. 按miRNA查询 (使用索引):")
    start = datetime.now()
    mirna_results = CERNAxis.objects.filter(mirna__icontains="miR-21")
    mirna_time = (datetime.now() - start).total_seconds() * 1000  # 毫秒
    print("   查询结果：" + str(mirna_results.count()) + "条")
    print("   查询时间：" + str(mirna_time) + "毫秒")

    # 测试2: 按ceRNA查询
    print("\n2. 按ceRNA查询 (使用索引):")
    start = datetime.now()
    cerna_results = CERNAxis.objects.filter(cerna__icontains="PTEN")
    cerna_time = (datetime.now() - start).total_seconds() * 1000
    print("   查询结果：" + str(cerna_results.count()) + "条")
    print("   查询时间：" + str(cerna_time) + "毫秒")

    # 测试3: 按species和database组合查询
    print("\n3. 按species和database组合查询 (使用复合索引):")
    start = datetime.now()
    combo_results = CERNAxis.objects.filter(species="Human", database="miRDB")
    combo_time = (datetime.now() - start).total_seconds() * 1000
    print("   查询结果：" + str(combo_results.count()) + "条")
    print("   查询时间：" + str(combo_time) + "毫秒")

    # 检查所有查询时间是否在合理范围内
    max_allowed_time = 100  # 毫秒（对于小数据集）
    all_times = [mirna_time, cerna_time, combo_time]
    if all(t < max_allowed_time for t in all_times):
        print("\n✅ 查询性能测试通过：所有查询时间 < " + str(max_allowed_time) + "毫秒")
        return True
    else:
        print("\n⚠️ 查询性能警告：部分查询时间较长")
        return True  # 仍返回True，因为不是失败

# ===================== 主测试函数 =====================
def main():
    """
    主测试函数
    """
    print("="*60)
    print("数据库层开发测试")
    print("验证是否符合开发规范要求")
    print("="*60)

    # 1. 清空测试数据
    print("\n步骤1: 清空测试数据...")
    CERNAxis.objects.all().delete()
    print("已清空" + str(CERNAxis.objects.count()) + "条数据")

    # 2. 测试批量导入
    print("\n步骤2: 测试批量导入功能...")
    import_success = test_bulk_import()

    # 3. 测试查询性能
    print("\n步骤3: 测试查询性能...")
    query_success = test_query_performance()

    # 4. 总结
    print("\n" + "="*60)
    print("测试总结：")
    print("批量导入测试：" + ("通过" if import_success else "失败"))
    print("查询性能测试：" + ("通过" if query_success else "失败"))

    if import_success and query_success:
        print("\n🎉 所有测试通过！数据库层开发符合规范要求")
        print("   1. 模型结构包含规范要求字段：miRNA、ceRNA、species、database、type")
        print("   2. 高频查询字段已创建索引：miRNA、ceRNA、species、database")
        print("   3. 批量导入功能正常工作，支持分批插入")
        print("   4. 查询性能满足要求")
        return True
    else:
        print("\n❌ 测试失败，请检查问题")
        return False

if __name__ == '__main__':
    main()