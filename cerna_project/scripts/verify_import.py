#!/usr/bin/env python
"""
验证数据导入结果
"""
import os
import sys

# 添加项目根目录到Python路径，以便Django能找到cerna_project模块
project_root = os.path.join(os.path.dirname(__file__), '..')  # ceRNAxis_backend/cerna_project
sys.path.insert(0, os.path.abspath(project_root))

import django

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cerna_project.settings')
django.setup()

from cerna_app.models import CERNAxis
from django.db.models import Count, Min, Max, Avg

def verify_import():
    """验证导入结果"""
    print("="*60)
    print("数据导入验证报告")
    print("="*60)

    # 1. 总记录数
    total_count = CERNAxis.objects.count()
    print(f"1. 总记录数: {total_count:,}")

    if total_count == 0:
        print("[ERROR] 数据库中没有记录")
        return

    # 2. 字段统计
    print("\n2. 字段统计:")

    # species分布
    species_stats = CERNAxis.objects.values('species').annotate(count=Count('id')).order_by('-count')
    print(f"  物种分布 (前10):")
    for stat in species_stats[:10]:
        print(f"    {stat['species']}: {stat['count']:,}")

    # cerna_type分布
    type_stats = CERNAxis.objects.values('cerna_type').annotate(count=Count('id')).order_by('-count')
    print(f"  ceRNA类型分布:")
    for stat in type_stats:
        print(f"    {stat['cerna_type']}: {stat['count']:,}")

    # database分布
    db_stats = CERNAxis.objects.values('database').annotate(count=Count('id')).order_by('-count')[:10]
    print(f"  数据库来源分布 (前10):")
    for stat in db_stats:
        db = stat['database'] if stat['database'] else '(空)'
        print(f"    {db}: {stat['count']:,}")

    # 3. 字段长度检查
    print("\n3. 字段长度检查:")

    # 检查mirna字段长度问题
    long_mirna = CERNAxis.objects.filter(mirna__length__gt=50).count()
    if long_mirna > 0:
        print(f"  [WARNING] mirna字段超过50字符的记录: {long_mirna:,}")
        # 显示示例
        examples = CERNAxis.objects.filter(mirna__length__gt=50).values('mirna').distinct()[:5]
        for ex in examples:
            print(f"    示例: {ex['mirna']} (长度: {len(ex['mirna'])})")
    else:
        print(f"  [OK] mirna字段长度正常 (≤50字符)")

    # 检查cerna字段长度问题
    long_cerna = CERNAxis.objects.filter(cerna__length__gt=50).count()
    if long_cerna > 0:
        print(f"  [WARNING] cerna字段超过50字符的记录: {long_cerna:,}")
    else:
        print(f"  [OK] cerna字段长度正常 (≤50字符)")

    # 4. 数据完整性检查
    print("\n4. 数据完整性检查:")

    # 空值检查
    missing_mirna = CERNAxis.objects.filter(mirna__isnull=True).count()
    missing_cerna = CERNAxis.objects.filter(cerna__isnull=True).count()
    missing_species = CERNAxis.objects.filter(species__isnull=True).count()

    print(f"  空miRNA记录: {missing_mirna:,}")
    print(f"  空ceRNA记录: {missing_cerna:,}")
    print(f"  空物种记录: {missing_species:,}")

    # 5. 最新记录
    print("\n5. 最新记录 (前5条):")
    latest = CERNAxis.objects.all().order_by('-create_time')[:5]
    for i, record in enumerate(latest, 1):
        print(f"  {i}. {record.mirna} - {record.cerna} ({record.species}, {record.cerna_type})")

    # 6. 导入质量评估
    print("\n6. 导入质量评估:")

    # 估算成功率 (基于总行数800万)
    estimated_total_rows = 8008330  # 之前wc命令的结果
    success_rate = total_count / estimated_total_rows * 100 if estimated_total_rows > 0 else 0

    print(f"  已导入记录: {total_count:,}")
    print(f"  原始CSV行数: {estimated_total_rows:,}")
    print(f"  估算成功率: {success_rate:.2f}%")

    if success_rate < 90:
        print(f"  [WARNING] 导入成功率较低，可能存在问题")
        print(f"    可能原因:")
        print(f"    1. 字段长度限制 (需要修改模型)")
        print(f"    2. 数据格式问题")
        print(f"    3. 数据库连接中断")
    elif success_rate >= 99:
        print(f"  [OK] 导入成功率很高")
    else:
        print(f"  [INFO] 导入成功率可接受")

    print("\n" + "="*60)
    print("验证完成")
    print("="*60)

if __name__ == '__main__':
    verify_import()