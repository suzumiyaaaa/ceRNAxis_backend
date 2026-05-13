#!/usr/bin/env python
"""
增强版数据导入脚本
- 字段长度验证和自动截断
- 更详细的错误日志
- 支持继续导入（不清空现有数据）的选项
- 性能优化
"""
import os
import csv
import sys
import django
from datetime import datetime

# 添加项目根目录到Python路径，以便Django能找到cerna_project模块
# 脚本位于: ceRNAxis_backend/cerna_project/scripts/import_real_data_v2.py
# 需要添加ceRNAxis_backend/cerna_project到Python路径
project_root = os.path.join(os.path.dirname(__file__), '..')  # ceRNAxis_backend/cerna_project
sys.path.insert(0, os.path.abspath(project_root))

# 初始化Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cerna_project.settings')
django.setup()

# 导入模型
from cerna_app.models import CERNAxis

# ===================== 核心配置 =====================
# 真实数据CSV文件路径（绝对路径）
CSV_FILE_PATH = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'ceRNA_ref.csv')
# 批量插入大小（对于800万行数据，建议1000-5000）
BATCH_SIZE = 3000
# 支持的CSV列名（规范要求字段）
REQUIRED_COLUMNS = ['miRNA', 'ceRNA', 'species', 'database', 'type']
# 可选列名
OPTIONAL_COLUMNS = ['disease', 'binding_score', 'regulate_type', 'reference']

# 模型字段最大长度（从models.py获取）
FIELD_MAX_LENGTHS = {
    'mirna': 200,
    'cerna': 200,
    'species': 100,
    'database': 200,
    'cerna_type': 50,  # 扩展长度以存储原始type值
    'disease': 100,
    'reference': 200,
}

# ===================== 辅助函数 =====================
def truncate_field(value, field_name, max_length):
    """截断字段值到最大长度，并记录警告"""
    if len(value) > max_length:
        truncated = value[:max_length]
        print(f"[WARNING] 字段 {field_name} 长度超过限制: {len(value)} > {max_length}, 已截断: '{truncated}'")
        return truncated
    return value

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

    # 直接映射species：保持原始值，不再转换'Homo sapiens'为'Human'
    species_mapped = species

    # 直接映射type：存储原始type值，不再进行复杂映射
    cerna_type = type_  # 直接存储原始type值

    # 长度验证和截断
    mirna = truncate_field(mirna, 'mirna', FIELD_MAX_LENGTHS['mirna'])
    cerna = truncate_field(cerna, 'cerna', FIELD_MAX_LENGTHS['cerna'])
    species_mapped = truncate_field(species_mapped, 'species', FIELD_MAX_LENGTHS['species'])
    database = truncate_field(database, 'database', FIELD_MAX_LENGTHS['database'])
    cerna_type = truncate_field(cerna_type, 'cerna_type', FIELD_MAX_LENGTHS['cerna_type'])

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
def import_large_csv(clear_existing=True):
    """
    批量导入CSV数据，支持百万级数据，分批插入避免内存溢出
    符合开发规范要求：分批插入，每批1000-5000条

    Args:
        clear_existing: 是否清空现有数据
    """
    start_time = datetime.now()
    print(f"[START] 开始导入数据：{start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"CSV文件：{CSV_FILE_PATH}")
    print(f"文件大小：{os.path.getsize(CSV_FILE_PATH) / (1024*1024*1024):.2f} GB")
    print(f"批量插入大小：{BATCH_SIZE}条/批（规范要求1000-5000）")
    print(f"规范要求字段：{', '.join(REQUIRED_COLUMNS)}")
    print(f"清空现有数据：{'是' if clear_existing else '否'}")

    # 清空现有数据（如果需要）
    if clear_existing:
        print("[CLEAR] 正在清空旧数据...")
        deleted_count = CERNAxis.objects.all().delete()[0]
        print(f"[SUCCESS] 已清空 {deleted_count} 条旧数据")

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
        if total_rows > 0:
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

    if current_count > 0:
        # 检查是否为交互式环境
        if sys.stdin.isatty():
            # 交互式环境，询问用户
            print("\n[OPTION] 选择导入策略：")
            print("  1. 清空现有数据并重新导入全部 (推荐，确保数据完整性)")
            print("  2. 保留现有数据，只导入新记录 (可能产生重复数据)")
            print("  3. 取消导入")

            choice = input("[INPUT] 请选择 (1/2/3): ").strip()

            if choice == '1':
                clear_existing = True
            elif choice == '2':
                clear_existing = False
                print("[INFO] 注意：保留现有数据，只导入新记录。可能会产生重复数据。")
            else:
                print("❌ 导入已取消")
                exit(0)
        else:
            # 非交互式环境，自动选择选项1（清空并重新导入）
            print("\n[INFO] 非交互式环境，自动选择选项1（清空现有数据并重新导入全部）")
            clear_existing = True
    else:
        clear_existing = True

    # 执行批量导入
    import_large_csv(clear_existing=clear_existing)