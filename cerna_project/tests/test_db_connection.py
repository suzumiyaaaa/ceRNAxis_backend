#!/usr/bin/env python
"""
测试数据库连接脚本
"""
import os
import sys
import django

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cerna_project.settings')

try:
    django.setup()
    print("[OK] Django环境初始化成功")
except Exception as e:
    print(f"[ERROR] Django环境初始化失败: {e}")
    sys.exit(1)

# 测试数据库连接
from django.db import connection

try:
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        result = cursor.fetchone()
        if result and result[0] == 1:
            print("[OK] 数据库连接测试成功")
        else:
            print("[ERROR] 数据库连接测试异常")
except Exception as e:
    print(f"[ERROR] 数据库连接失败: {e}")
    print("请检查:")
    print("1. PostgreSQL服务是否运行")
    print("2. 数据库 'cerna_db' 是否存在")
    print("3. settings.py中的用户名密码是否正确")
    print("4. 网络连接是否正常")
    sys.exit(1)

# 检查CERNAxis表是否存在
from django.db import connection
try:
    table_exists = 'cerna_app_cernaxis' in connection.introspection.table_names()
    if table_exists:
        print("[OK] CERNAxis表已存在")
        # 统计现有数据
        from cerna_app.models import CERNAxis
        count = CERNAxis.objects.count()
        print(f"   当前有 {count:,} 条记录")
    else:
        print("[WARNING] CERNAxis表不存在，需要运行迁移")
        print("   运行: python manage.py makemigrations")
        print("   运行: python manage.py migrate")
except Exception as e:
    print(f"[ERROR] 检查表失败: {e}")