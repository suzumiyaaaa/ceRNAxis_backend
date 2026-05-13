import os
import csv
import django
from datetime import datetime

# 初始化Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cerna_project.settings')
django.setup()

# 导入模型
from cerna_app.models import CERNAxis

# ===================== 核心配置 =====================
# 真实数据CSV文件路径（绝对路径）
import os
CSV_FILE_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'ceRNA_ref.csv')
# 批量插入大小（对于800万行数据，建议1000-5000）
BATCH_SIZE = 3000
# 支持的CSV列名（规范要求字段）
REQUIRED_COLUMNS = ['miRNA', 'ceRNA', 'species', 'database', 'type']
# 可选列名
OPTIONAL_COLUMNS = ['disease', 'binding_score', 'regulate_type', 'reference']

# ===================== 数据映射函数 =====================
def map_data(row):
    """
    将CSV行数据映射为CERNAxis模型字段
    规范要求字段：miRNA、ceRNA、species、database、type
    注意：CSV文件第一列是空列名（索引），第二列才是miRNA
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
        disease=None,  # 可选字段
        binding_score=None,  # 可选字段，如果没有数据就留空
        regulate_type='unknown',  # 默认未知调控类型
        reference=database if database else 'Unknown'  # 用数据库名称作为参考文献
    )

# ===================== 批量导入函数 =====================
def import_large_csv():
    """
    批量导入CSV数据，支持百万级数据，分批插入避免内存溢出
    符合开发规范要求：分批插入，每批1000-5000条
    """
    start_time = datetime.now()
    print(f"[START] 开始导入数据：{start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"CSV文件：{CSV_FILE_PATH}")
    print(f"文件大小：{os.path.getsize(CSV_FILE_PATH) / (1024*1024*1024):.2f} GB")
    print(f"批量插入大小：{BATCH_SIZE}条/批（规范要求1000-5000）")
    print(f"规范要求字段：{', '.join(REQUIRED_COLUMNS)}")

    # 统计变量
    total_rows = 0  # 总行数
    success_rows = 0  # 成功导入数
    fail_rows = 0  # 失败数
    batch_data = []  # 批量数据缓存

    try:
        # 验证CSV文件是否存在
        if not os.path.exists(CSV_FILE_PATH):
            print(f"❌ 错误：CSV文件不存在 - {CSV_FILE_PATH}")
            return

        # 打开CSV（用utf-8-sig编码，处理BOM头）
        with open(CSV_FILE_PATH, 'r', encoding='utf-8-sig') as f:
            # 用DictReader按列名读取，自动跳过空行
            reader = csv.DictReader(f)

            # 检查CSV列名是否包含必需字段
            csv_columns = reader.fieldnames
            if csv_columns:
                print(f"[INFO] CSV列名：{csv_columns}")
                missing_columns = [col for col in REQUIRED_COLUMNS if col not in csv_columns]
                if missing_columns:
                    print(f"[WARNING] 警告：缺少规范要求的列 - {missing_columns}")
                    print(f"   可用列：{csv_columns}")
                    print("   将尝试继续导入，但可能缺少必要字段")
            else:
                print("❌ 错误：CSV文件没有列名或为空")
                return

            for row in reader:
                total_rows += 1
                # 每50000行显示一次进度（800万行约显示160次）
                if total_rows % 50000 == 0:
                    print(f"[PROGRESS] 处理中... 已读取{total_rows:,}行，成功{success_rows:,}条，失败{fail_rows:,}条")

                # 映射数据
                model_data = map_data(row)
                if model_data:
                    batch_data.append(model_data)
                else:
                    fail_rows += 1

                # 批量插入：达到BATCH_SIZE或最后一批
                if len(batch_data) >= BATCH_SIZE:
                    try:
                        CERNAxis.objects.bulk_create(batch_data, batch_size=BATCH_SIZE)
                        success_rows += len(batch_data)
                        batch_data = []  # 清空缓存
                        # 每导入10万条打印一次进度
                        if success_rows % 100000 == 0:
                            print(f"[SUCCESS] 已导入{success_rows:,}条，总行数{total_rows:,}，失败{fail_rows:,}条")
                    except Exception as batch_error:
                        print(f"[WARNING] 批量插入失败：{str(batch_error)}")
                        print(f"   尝试单条插入...")
                        # 失败时尝试单条插入
                        single_success = 0
                        for item in batch_data:
                            try:
                                item.save()
                                single_success += 1
                            except Exception as e:
                                print(f"   单条插入失败：{str(e)}")
                                fail_rows += 1
                        success_rows += single_success
                        batch_data = []
                        print(f"   单条插入成功{single_success}条")

            # 处理最后一批数据
            if batch_data:
                try:
                    CERNAxis.objects.bulk_create(batch_data, batch_size=len(batch_data))
                    success_rows += len(batch_data)
                except Exception as last_batch_error:
                    print(f"[WARNING] 最后一批插入失败：{str(last_batch_error)}")
                    # 尝试单条插入最后一批
                    single_success = 0
                    for item in batch_data:
                        try:
                            item.save()
                            single_success += 1
                        except Exception as e:
                            print(f"   最后一批单条插入失败：{str(e)}")
                            fail_rows += 1
                    success_rows += single_success

        # 计算耗时
        end_time = datetime.now()
        cost_time = (end_time - start_time).total_seconds()

        # 打印最终结果
        print("\n" + "="*60)
        print(f"[COMPLETE] 导入完成！")
        print(f"总耗时：{cost_time:.2f}秒 ({cost_time/60:.2f}分钟)")
        print(f"总行数：{total_rows:,}")
        print(f"成功导入：{success_rows:,}条")
        print(f"失败/跳过：{fail_rows:,}条")
        print(f"成功率：{success_rows/total_rows*100:.2f}%")
        print(f"数据库总条数：{CERNAxis.objects.count():,}")
        print("="*60)

    except Exception as e:
        print(f"\n❌ 导入失败：{str(e)}")
        # 处理未完成的批量数据（可选）
        if batch_data:
            try:
                CERNAxis.objects.bulk_create(batch_data)
                print(f"[WARNING] 已紧急导入最后{len(batch_data)}条数据")
            except:
                pass

# ===================== 执行导入 =====================
if __name__ == '__main__':
    # 首先检查数据库当前状态
    current_count = CERNAxis.objects.count()
    print(f"[PROGRESS] 数据库当前有 {current_count:,} 条记录")

    # 自动确认清空数据（批量导入）
    confirm = 'y'
    print(f"[WARNING]  确定要清空数据库中的 {current_count:,} 条记录并导入新数据吗？(y/N): {confirm}")
    # if confirm.lower() != 'y':
    #     print("❌ 导入已取消")
    #     exit(0)

    # 清空旧数据
    print("[CLEAR] 正在清空旧数据...")
    CERNAxis.objects.all().delete()
    print("[SUCCESS] 已清空旧数据")

    # 执行批量导入
    import_large_csv()