#!/usr/bin/env python
"""
测试组合类型导入
导入前10万行数据，验证组合类型信息是否保留
"""
import os
import sys
import csv
import django
from datetime import datetime

# 添加项目根目录到Python路径
project_root = os.path.join(os.path.dirname(__file__), '..')  # ceRNAxis_backend/cerna_project
sys.path.insert(0, os.path.abspath(project_root))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cerna_project.settings')
django.setup()

from cerna_app.models import CERNAxis
from django.db.models import Count

CSV_FILE_PATH = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'ceRNA_ref.csv')
CSV_FILE_PATH = os.path.abspath(CSV_FILE_PATH)
MAX_ROWS = 100000  # 只导入前10万行
BATCH_SIZE = 5000

def truncate_field(value, field_name, max_length):
    if len(value) > max_length:
        truncated = value[:max_length]
        print(f"[WARNING] 字段 {field_name} 长度超过限制: {len(value)} > {max_length}, 已截断: '{truncated}'")
        return truncated
    return value

FIELD_MAX_LENGTHS = {
    'mirna': 200,
    'cerna': 200,
    'species': 100,
    'database': 200,
    'cerna_type': 50,
    'disease': 100,
    'reference': 200,
}

def main():
    print(f"[START] 开始测试导入前{MAX_ROWS:,}行数据")
    print(f"CSV文件: {CSV_FILE_PATH}")
    print(f"文件存在: {os.path.exists(CSV_FILE_PATH)}")

    # 清空现有数据
    current_count = CERNAxis.objects.count()
    if current_count > 0:
        print(f"[CLEAR] 清空现有 {current_count:,} 条记录")
        CERNAxis.objects.all().delete()

    total_rows = 0
    success_rows = 0
    fail_rows = 0
    batch_data = []
    composite_type_count = 0  # 组合类型计数

    try:
        with open(CSV_FILE_PATH, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            csv_columns = reader.fieldnames
            print(f"[INFO] CSV列名: {csv_columns}")

            for row in reader:
                total_rows += 1
                if total_rows > MAX_ROWS:
                    break

                if total_rows % 10000 == 0:
                    print(f"[PROGRESS] 已读取 {total_rows:,} 行")

                # 清洗字段
                mirna = row.get('miRNA', '').strip()
                cerna = row.get('ceRNA', '').strip()
                species = row.get('species', '').strip()
                database = row.get('database', '').strip()
                type_ = row.get('type', '').strip()

                # 检查是否为组合类型
                if ';' in type_:
                    composite_type_count += 1
                    if composite_type_count <= 5:
                        print(f"[COMPOSITE] 发现组合类型 (第{total_rows}行): '{type_}'")

                # 跳过空值行
                if not mirna or not cerna:
                    fail_rows += 1
                    continue

                # 直接映射字段，保留原始值
                species_mapped = species
                cerna_type = type_

                # 长度验证和截断
                mirna = truncate_field(mirna, 'mirna', FIELD_MAX_LENGTHS['mirna'])
                cerna = truncate_field(cerna, 'cerna', FIELD_MAX_LENGTHS['cerna'])
                species_mapped = truncate_field(species_mapped, 'species', FIELD_MAX_LENGTHS['species'])
                database = truncate_field(database, 'database', FIELD_MAX_LENGTHS['database'])
                cerna_type = truncate_field(cerna_type, 'cerna_type', FIELD_MAX_LENGTHS['cerna_type'])

                # 构建模型数据
                model_data = CERNAxis(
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
                batch_data.append(model_data)

                # 批量插入
                if len(batch_data) >= BATCH_SIZE:
                    try:
                        CERNAxis.objects.bulk_create(batch_data, batch_size=BATCH_SIZE)
                        success_rows += len(batch_data)
                        batch_data = []
                    except Exception as batch_error:
                        print(f"[ERROR] 批量插入失败: {str(batch_error)}")
                        fail_rows += len(batch_data)
                        batch_data = []

            # 最后一批
            if batch_data:
                try:
                    CERNAxis.objects.bulk_create(batch_data, batch_size=len(batch_data))
                    success_rows += len(batch_data)
                except Exception as e:
                    print(f"[ERROR] 最后一批插入失败: {str(e)}")
                    fail_rows += len(batch_data)

        print("\n" + "="*60)
        print(f"[COMPLETE] 测试导入完成")
        print(f"总读取行数: {total_rows:,}")
        print(f"成功导入: {success_rows:,}条")
        print(f"失败/跳过: {fail_rows:,}条")
        print(f"组合类型记录数: {composite_type_count:,}")
        print(f"数据库总条数: {CERNAxis.objects.count():,}")

        # 检查组合类型是否在数据库中保留
        print("\n[验证] 检查组合类型存储情况:")
        composite_in_db = CERNAxis.objects.filter(cerna_type__contains=';').count()
        print(f"  数据库中包含分号的组合类型记录: {composite_in_db}")

        if composite_in_db > 0:
            print(f"  [SUCCESS] 组合类型信息已保留")
            samples = CERNAxis.objects.filter(cerna_type__contains=';').values('cerna_type').distinct()[:5]
            for i, sample in enumerate(samples, 1):
                print(f"    示例{i}: {sample['cerna_type']}")
        else:
            print(f"  [WARNING] 未找到组合类型记录")
            # 检查所有类型分布
            type_stats = CERNAxis.objects.values('cerna_type').annotate(count=Count('id')).order_by('-count')[:10]
            print(f"  前10种类型分布:")
            for stat in type_stats:
                print(f"    {stat['cerna_type']}: {stat['count']:,}")

        print("="*60)

    except Exception as e:
        print(f"\n❌ 导入失败: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()