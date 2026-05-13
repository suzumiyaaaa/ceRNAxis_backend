#!/usr/bin/env python
"""
完整数据导入脚本
- 清空现有数据
- 导入全部CSV记录
- 字段长度验证
- 进度报告
"""
import os
import csv
import sys
import django
from datetime import datetime

# 添加项目根目录到Python路径，以便Django能找到cerna_project模块
# 脚本位于: ceRNAxis_backend/cerna_project/scripts/import_full_final.py
# 需要添加ceRNAxis_backend/cerna_project到Python路径
project_root = os.path.join(os.path.dirname(__file__), '..')  # ceRNAxis_backend/cerna_project
sys.path.insert(0, os.path.abspath(project_root))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cerna_project.settings')
django.setup()

from cerna_app.models import CERNAxis

CSV_FILE_PATH = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'ceRNA_ref.csv')
CSV_FILE_PATH = os.path.abspath(CSV_FILE_PATH)  # 转换为绝对路径
print(f'[DEBUG] CSV文件路径: {CSV_FILE_PATH}')
print(f'[DEBUG] 文件存在: {os.path.exists(CSV_FILE_PATH)}')
BATCH_SIZE = 3000  # 规范要求1000-5000

FIELD_MAX_LENGTHS = {
    'mirna': 200,
    'cerna': 200,
    'species': 100,
    'database': 200,
    'cerna_type': 50,  # 扩展长度以存储原始type值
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

    species_mapped = species  # 直接映射，不再转换'Homo sapiens'为'Human'

    cerna_type = type_  # 直接映射，存储原始type值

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
    print('[DEBUG] Main function started', flush=True)
    start_time = datetime.now()
    print(f"[START] 开始导入数据: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"CSV文件: {CSV_FILE_PATH}")
    # print(f"文件大小: {os.path.getsize(CSV_FILE_PATH) / (1024*1024*1024):.2f} GB")
    print(f"批量插入大小: {BATCH_SIZE}条/批")

    # 清空现有数据
    current_count = CERNAxis.objects.count()
    print(f"[PROGRESS] 数据库当前有 {current_count:,} 条记录")
    if current_count > 0:
        print("[CLEAR] 正在清空旧数据...")
        deleted_count = CERNAxis.objects.all().delete()[0]
        print(f"[SUCCESS] 已清空 {deleted_count} 条旧数据")

    total_rows = 0
    success_rows = 0
    fail_rows = 0
    batch_data = []

    try:
        with open(CSV_FILE_PATH, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            csv_columns = reader.fieldnames
            if csv_columns:
                print(f"[INFO] CSV列名: {csv_columns}")
            else:
                print("❌ 错误: CSV文件没有列名或为空")
                return

            for row in reader:
                total_rows += 1

                # 每50,000行显示进度
                if total_rows % 50000 == 0:
                    print(f"[PROGRESS] 处理中... 已读取{total_rows:,}行，成功{success_rows:,}条，失败{fail_rows:,}条")

                model_data = map_data(row)
                if model_data:
                    batch_data.append(model_data)
                else:
                    fail_rows += 1

                # 批量插入
                if len(batch_data) >= BATCH_SIZE:
                    try:
                        CERNAxis.objects.bulk_create(batch_data, batch_size=BATCH_SIZE)
                        success_rows += len(batch_data)
                        batch_data = []
                        # 每100,000条打印进度
                        if success_rows % 100000 == 0:
                            print(f"[SUCCESS] 已导入{success_rows:,}条，总行数{total_rows:,}，失败{fail_rows:,}条")
                    except Exception as batch_error:
                        print(f"[WARNING] 批量插入失败: {str(batch_error)}")
                        print(f"   尝试单条插入...")
                        single_success = 0
                        for item in batch_data:
                            try:
                                item.save()
                                single_success += 1
                            except Exception as e:
                                print(f"   单条插入失败: {str(e)}")
                                fail_rows += 1
                        success_rows += single_success
                        batch_data = []
                        print(f"   单条插入成功{single_success}条")

            # 最后一批
            if batch_data:
                try:
                    CERNAxis.objects.bulk_create(batch_data, batch_size=len(batch_data))
                    success_rows += len(batch_data)
                except Exception as last_batch_error:
                    print(f"[WARNING] 最后一批插入失败: {str(last_batch_error)}")
                    single_success = 0
                    for item in batch_data:
                        try:
                            item.save()
                            single_success += 1
                        except Exception as e:
                            print(f"   最后一批单条插入失败: {str(e)}")
                            fail_rows += 1
                    success_rows += single_success

        end_time = datetime.now()
        cost_time = (end_time - start_time).total_seconds()

        print("\n" + "="*60)
        print(f"[COMPLETE] 导入完成!")
        print(f"总耗时: {cost_time:.2f}秒 ({cost_time/60:.2f}分钟)")
        print(f"总行数: {total_rows:,}")
        print(f"成功导入: {success_rows:,}条")
        print(f"失败/跳过: {fail_rows:,}条")
        if total_rows > 0:
            print(f"成功率: {success_rows/total_rows*100:.2f}%")
        print(f"数据库总条数: {CERNAxis.objects.count():,}")
        print("="*60)

    except Exception as e:
        print(f"\n❌ 导入失败: {str(e)}")
        import traceback
        traceback.print_exc()
        if batch_data:
            try:
                CERNAxis.objects.bulk_create(batch_data)
                print(f"[WARNING] 已紧急导入最后{len(batch_data)}条数据")
            except:
                pass

if __name__ == '__main__':
    main()