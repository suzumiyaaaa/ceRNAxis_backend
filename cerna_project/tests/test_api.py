"""
API测试脚本
用于快速测试ceRNAxis数据库API端点的功能。
"""

import requests
import json

# API基础URL
BASE_URL = 'http://localhost:8000/api/cerna'

def test_database_records():
    """测试获取数据库记录"""
    print('[TEST] Testing /database/records endpoint...')

    # 测试基本分页
    response = requests.get(f'{BASE_URL}/database/records?page=1&pageSize=5')
    print(f'  Status: {response.status_code}')
    if response.status_code == 200:
        data = response.json()
        print(f'  Success: {data.get("success")}')
        print(f'  Message: {data.get("message")}')
        records_count = len(data.get('data', {}).get('data', []))
        print(f'  Records returned: {records_count}')
    else:
        print(f'  Error: {response.text}')
    print()

def test_database_statistics():
    """测试数据库统计信息"""
    print('[STATS] Testing /database/statistics endpoint...')

    response = requests.get(f'{BASE_URL}/database/statistics')
    print(f'  Status: {response.status_code}')
    if response.status_code == 200:
        data = response.json()
        print(f'  Success: {data.get("success")}')
        print(f'  Total records: {data.get("data", {}).get("totalRecords", 0)}')
        print(f'  Last updated: {data.get("data", {}).get("lastUpdated", "N/A")}')
    else:
        print(f'  Error: {response.text}')
    print()

def test_database_filter_options():
    """测试筛选器选项"""
    print('[FILTER] Testing /database/filter-options endpoint...')

    response = requests.get(f'{BASE_URL}/database/filter-options')
    print(f'  Status: {response.status_code}')
    if response.status_code == 200:
        data = response.json()
        print(f'  Success: {data.get("success")}')

        filter_data = data.get('data', {})
        print(f'  Species options: {len(filter_data.get("species", []))}')
        print(f'  Tissue options: {len(filter_data.get("tissues", []))}')
        print(f'  Database source options: {len(filter_data.get("databaseSources", []))}')
    else:
        print(f'  Error: {response.text}')
    print()

def test_database_export():
    """测试数据导出"""
    print('[EXPORT] Testing /database/export endpoint...')

    # 测试CSV导出
    response = requests.get(f'{BASE_URL}/database/export?format=csv&pageSize=5')
    print(f'  CSV Export - Status: {response.status_code}')
    if response.status_code == 200:
        print(f'  Content-Type: {response.headers.get("Content-Type")}')
        print(f'  Content-Disposition: {response.headers.get("Content-Disposition")}')
        print(f'  Data size: {len(response.content)} bytes')
    else:
        print(f'  Error: {response.text}')
    print()

def test_search_filter():
    """测试搜索和筛选功能"""
    print('[SEARCH] Testing search and filter functionality...')

    # 测试单关键词搜索
    response = requests.get(f'{BASE_URL}/database/records?search=GENE&pageSize=3')
    print(f'  Search for "GENE" - Status: {response.status_code}')
    if response.status_code == 200:
        data = response.json()
        records = data.get('data', {}).get('data', [])
        print(f'  Found {len(records)} records matching "GENE"')

    # 测试多关键词搜索（空格分隔）
    print()
    print('  Testing multi-keyword search...')

    # 测试"Human Liver"搜索（可能匹配物种为Human且组织为Liver的记录）
    response = requests.get(f'{BASE_URL}/database/records?search=Human Liver&pageSize=5')
    print(f'  Search for "Human Liver" - Status: {response.status_code}')
    if response.status_code == 200:
        data = response.json()
        records = data.get('data', {}).get('data', [])
        print(f'  Found {len(records)} records matching both "Human" and "Liver"')

        # 显示匹配的记录详情
        for i, record in enumerate(records[:3]):  # 只显示前3个
            print(f'    Record {i+1}: {record.get("gene_symbol")} - {record.get("species")} - {record.get("tissue")}')

    # 测试"Brain GENE"搜索
    print()
    response = requests.get(f'{BASE_URL}/database/records?search=Brain GENE&pageSize=5')
    print(f'  Search for "Brain GENE" - Status: {response.status_code}')
    if response.status_code == 200:
        data = response.json()
        records = data.get('data', {}).get('data', [])
        print(f'  Found {len(records)} records matching both "Brain" and "GENE"')

    print()

def test_all_endpoints():
    """测试所有端点"""
    print('>>> Starting API tests...')
    print('=' * 50)

    # 检查服务器是否运行
    try:
        requests.get('http://localhost:8000', timeout=5)
        print('[OK] Django server is running')
    except requests.exceptions.ConnectionError:
        print('[ERROR] Django server is not running')
        print('Please start the server with: python manage.py runserver')
        return

    print()

    # 运行各个测试
    test_database_records()
    test_database_statistics()
    test_database_filter_options()
    test_database_export()
    test_search_filter()

    print('=' * 50)
    print('[OK] API tests completed!')

if __name__ == '__main__':
    test_all_endpoints()