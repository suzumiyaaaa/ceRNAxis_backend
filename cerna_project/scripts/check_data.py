#!/usr/bin/env python
"""
检查当前数据库状态
"""
import os
import django

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cerna_project.settings')
django.setup()

from cerna_app.models import CERNAxis

# 检查当前数据
count = CERNAxis.objects.count()
print(f"当前CERNAxis表记录数: {count:,}")

if count > 0:
    # 显示一些样本
    print("\n前5条记录:")
    for i, record in enumerate(CERNAxis.objects.all()[:5], 1):
        print(f"{i}. {record.mirna} - {record.cerna} ({record.species})")

    # 检查字段长度
    print("\n字段长度统计:")
    import random
    sample_records = CERNAxis.objects.all().order_by('?')[:10]  # 随机取样10条
    for i, record in enumerate(sample_records, 1):
        mirna_len = len(record.mirna) if record.mirna else 0
        cerna_len = len(record.cerna) if record.cerna else 0
        database_len = len(record.database) if record.database else 0
        print(f"{i}. mirna: {mirna_len} chars, cerna: {cerna_len} chars, database: {database_len} chars")