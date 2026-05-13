#!/usr/bin/env python
"""
ceRNA互作数据API测试脚本
测试新开发的API接口：
1. 数据导入API (cerna/import/)
2. 数据查询API (cerna/query/)
"""

import requests
import json
import csv
import io
import os
import sys
from pathlib import Path

# API基础URL
BASE_URL = 'http://localhost:8000/api/cerna'

def create_test_csv():
    """创建测试CSV数据（符合规范要求字段）"""
    csv_data = """miRNA,ceRNA,species,database,type,disease,binding_score,regulate_type,reference
hsa-miR-21-5p,TP53,Homo sapiens,miRDB,lncRNA,Breast Cancer,85.5,负向调控,PMID:12345678
hsa-miR-34a-5p,CDKN1A,Homo sapiens,TargetScan,mRNA,Lung Cancer,92.3,正向调控,PMID:23456789
hsa-let-7a-5p,KRAS,Homo sapiens,miRTarBase,circRNA,Pancreatic Cancer,78.9,unknown,PMID:34567890
hsa-miR-155-5p,SOCS1,Mouse,miRDB,mRNA,Inflammation,88.2,负向调控,PMID:45678901
hsa-miR-200c-3p,ZEB1,Homo sapiens,TargetScan,lncRNA,Ovarian Cancer,76.5,正向调控,PMID:56789012
hsa-miR-146a-5p,TRAF6,Rat,miRTarBase,mRNA,Autoimmune Disease,81.4,unknown,PMID:67890123
hsa-miR-221-3p,CDKN1B,Homo sapiens,miRDB,circRNA,Thyroid Cancer,89.7,负向调控,PMID:78901234
hsa-miR-17-5p,E2F1,Homo sapiens,TargetScan,mRNA,Prostate Cancer,94.1,正向调控,PMID:89012345
hsa-miR-29b-3p,COL1A1,Homo sapiens,miRTarBase,lncRNA,Liver Fibrosis,72.8,unknown,PMID:90123456
hsa-miR-125b-5p,BAK1,Homo sapiens,miRDB,mRNA,Neurodegenerative,83.6,负向调控,PMID:01234567
"""
    return csv_data

def test_cerna_import():
    """测试数据导入API"""
    print('[TEST] Testing /cerna/import endpoint...')

    # 创建测试CSV文件
    csv_content = create_test_csv()
    csv_file = io.BytesIO(csv_content.encode('utf-8'))

    try:
        # 构建文件上传请求
        files = {'file': ('test_data.csv', csv_file, 'text/csv')}
        response = requests.post(f'{BASE_URL}/cerna/import/', files=files)

        print(f'  Status: {response.status_code}')
        if response.status_code == 200:
            data = response.json()
            print(f'  Success: {data.get("success")}')
            print(f'  Message: {data.get("message")}')
            if data.get('data'):
                print(f'  Imported: {data.get("data", {}).get("imported", 0)} records')
                print(f'  Skipped: {data.get("data", {}).get("skipped", 0)} records')
        else:
            print(f'  Error: {response.text}')

        print()
        return response.status_code == 200
    except Exception as e:
        print(f'  Exception: {str(e)}')
        print()
        return False

def test_cerna_query_basic():
    """测试基本查询（分页）"""
    print('[TEST] Testing /cerna/query endpoint (basic pagination)...')

    try:
        response = requests.get(f'{BASE_URL}/cerna/query/?page=1&pageSize=5')
        print(f'  Status: {response.status_code}')
        if response.status_code == 200:
            data = response.json()
            print(f'  Success: {data.get("success")}')
            print(f'  Message: {data.get("message")}')
            print(f'  Total: {data.get("data", {}).get("total", 0)} records')
            print(f'  Page: {data.get("data", {}).get("page", 1)}')
            print(f'  PageSize: {data.get("data", {}).get("pageSize", 5)}')
            records = data.get('data', {}).get('data', [])
            print(f'  Records returned: {len(records)}')

            # 显示前3条记录
            for i, record in enumerate(records[:3]):
                print(f'    {i+1}. {record.get("mirna")} -> {record.get("cerna")} ({record.get("species")})')
        else:
            print(f'  Error: {response.text}')

        print()
        return response.status_code == 200
    except Exception as e:
        print(f'  Exception: {str(e)}')
        print()
        return False

def test_cerna_query_search():
    """测试全字段关键词检索"""
    print('[TEST] Testing /cerna/query endpoint (full-text search)...')

    try:
        response = requests.get(f'{BASE_URL}/cerna/query/?search=hsa-miR-21')
        print(f'  Status: {response.status_code}')
        if response.status_code == 200:
            data = response.json()
            print(f'  Success: {data.get("success")}')
            print(f'  Message: {data.get("message")}')
            records = data.get('data', {}).get('data', [])
            print(f'  Records found: {len(records)}')
            for record in records:
                print(f'    - {record.get("mirna")} -> {record.get("cerna")}')
        else:
            print(f'  Error: {response.text}')

        print()
        return response.status_code == 200
    except Exception as e:
        print(f'  Exception: {str(e)}')
        print()
        return False

def test_cerna_query_filter():
    """测试多条件筛选"""
    print('[TEST] Testing /cerna/query endpoint (multi-filter)...')

    try:
        response = requests.get(f'{BASE_URL}/cerna/query/?species=Human&cerna_type=mRNA&min_binding_score=80')
        print(f'  Status: {response.status_code}')
        if response.status_code == 200:
            data = response.json()
            print(f'  Success: {data.get("success")}')
            print(f'  Message: {data.get("message")}')
            records = data.get('data', {}).get('data', [])
            print(f'  Records found: {len(records)}')
            for record in records:
                print(f'    - {record.get("mirna")} -> {record.get("cerna")} (Score: {record.get("binding_score")}, Type: {record.get("cerna_type")})')
        else:
            print(f'  Error: {response.text}')

        print()
        return response.status_code == 200
    except Exception as e:
        print(f'  Exception: {str(e)}')
        print()
        return False

def test_cerna_query_combined():
    """测试组合查询（搜索+筛选）"""
    print('[TEST] Testing /cerna/query endpoint (combined search + filter)...')

    try:
        response = requests.get(f'{BASE_URL}/cerna/query/?search=Cancer&species=Human&cerna_type=lncRNA')
        print(f'  Status: {response.status_code}')
        if response.status_code == 200:
            data = response.json()
            print(f'  Success: {data.get("success")}')
            print(f'  Message: {data.get("message")}')
            records = data.get('data', {}).get('data', [])
            print(f'  Records found: {len(records)}')
            for record in records:
                print(f'    - {record.get("mirna")} -> {record.get("cerna")} (Disease: {record.get("disease")})')
        else:
            print(f'  Error: {response.text}')

        print()
        return response.status_code == 200
    except Exception as e:
        print(f'  Exception: {str(e)}')
        print()
        return False

def main():
    """主测试函数"""
    print("=" * 60)
    print("ceRNA互作数据API测试")
    print("=" * 60)
    print()

    # 检查API服务器是否运行
    try:
        print("[INFO] 检查API服务器连接...")
        test_response = requests.get(f'{BASE_URL}/database/records?page=1&pageSize=1', timeout=5)
        if test_response.status_code != 200:
            print(f"[ERROR] API服务器未运行或连接失败 (HTTP {test_response.status_code})")
            print("请先启动Django服务器: python manage.py runserver")
            print()
            return False
        print("[INFO] API服务器连接成功")
        print()
    except requests.exceptions.ConnectionError:
        print("[ERROR] 无法连接到API服务器 (ConnectionError)")
        print("请先启动Django服务器: python manage.py runserver")
        print()
        return False

    # 运行测试
    tests = [
        ("数据导入", test_cerna_import),
        ("基本分页查询", test_cerna_query_basic),
        ("全字段关键词检索", test_cerna_query_search),
        ("多条件筛选", test_cerna_query_filter),
        ("组合查询", test_cerna_query_combined),
    ]

    passed = 0
    total = len(tests)

    for test_name, test_func in tests:
        print(f"[TEST] 开始测试: {test_name}")
        if test_func():
            print(f"[PASS] {test_name} 测试通过")
            passed += 1
        else:
            print(f"[FAIL] {test_name} 测试失败")
        print()

    # 测试总结
    print("=" * 60)
    print("测试总结")
    print("=" * 60)
    print(f"总共测试: {total}")
    print(f"通过: {passed}")
    print(f"失败: {total - passed}")

    if passed == total:
        print("\n✅ 所有API测试通过!")
    else:
        print(f"\n❌ {total - passed} 项测试失败")

    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)