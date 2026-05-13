"""
可视化模块API测试脚本
用于测试新添加的三个可视化API端点：网络拓扑图、基因相关性网络、表达谱热图
"""

import requests
import json

# API基础URL
BASE_URL = 'http://localhost:8000/api/cerna'

def test_network_topology():
    """测试网络拓扑图API"""
    print('[TEST] Testing /network/topology endpoint...')

    # 测试不带参数
    response = requests.get(f'{BASE_URL}/network/topology/')
    print(f'  Status: {response.status_code}')
    if response.status_code == 200:
        data = response.json()
        print(f'  Success: {data.get("success")}')
        nodes_count = len(data.get('data', {}).get('nodes', []))
        edges_count = len(data.get('data', {}).get('edges', []))
        print(f'  Nodes: {nodes_count}, Edges: {edges_count}')

        # 显示一些节点信息
        nodes = data.get('data', {}).get('nodes', [])
        if nodes:
            print(f'  Sample nodes: {nodes[:2]}')
    else:
        print(f'  Error: {response.text}')
    print()

def test_correlation_network():
    """测试基因相关性网络API"""
    print('[TEST] Testing /network/correlation endpoint...')

    # 测试不带参数
    response = requests.get(f'{BASE_URL}/network/correlation/')
    print(f'  Status: {response.status_code}')
    if response.status_code == 200:
        data = response.json()
        print(f'  Success: {data.get("success")}')
        nodes_count = len(data.get('data', {}).get('nodes', []))
        edges_count = len(data.get('data', {}).get('edges', []))
        print(f'  Nodes: {nodes_count}, Edges: {edges_count}')

        # 显示一些边信息
        edges = data.get('data', {}).get('edges', [])
        if edges:
            print(f'  Sample edges: {edges[:2]}')
    else:
        print(f'  Error: {response.text}')
    print()

def test_expression_heatmap():
    """测试表达谱热图API"""
    print('[TEST] Testing /expression/heatmap endpoint...')

    # 测试矩阵格式（默认）
    response = requests.get(f'{BASE_URL}/expression/heatmap/')
    print(f'  Matrix format - Status: {response.status_code}')
    if response.status_code == 200:
        data = response.json()
        print(f'  Success: {data.get("success")}')

        heatmap_data = data.get('data', {})
        genes = heatmap_data.get('genes', [])
        samples = heatmap_data.get('samples', [])
        matrix = heatmap_data.get('expression', [])
        object_data = heatmap_data.get('expressionData', [])

        print(f'  Genes: {len(genes)} ({genes})')
        print(f'  Samples: {len(samples)}')

        if matrix:
            print(f'  Matrix shape: {len(matrix)} x {len(matrix[0]) if matrix else 0}')
        elif object_data:
            print(f'  Object data points: {len(object_data)}')

    print()

    # 测试对象数组格式
    response = requests.get(f'{BASE_URL}/expression/heatmap/?format=object')
    print(f'  Object format - Status: {response.status_code}')
    if response.status_code == 200:
        data = response.json()
        print(f'  Success: {data.get("success")}')

        heatmap_data = data.get('data', {})
        object_data = heatmap_data.get('expressionData', [])
        print(f'  Object data points: {len(object_data)}')
    else:
        print(f'  Error: {response.text}')
    print()

def test_with_parameters():
    """测试带参数的API调用"""
    print('[PARAM TEST] Testing APIs with parameters...')

    # 测试物种筛选
    response = requests.get(f'{BASE_URL}/network/topology/?species=Human')
    print(f'  Network topology with species=Human - Status: {response.status_code}')
    if response.status_code == 200:
        data = response.json()
        nodes = data.get('data', {}).get('nodes', [])
        print(f'  Nodes returned: {len(nodes)}')

    print()

    # 测试相关性阈值
    response = requests.get(f'{BASE_URL}/network/correlation/?minCorrelation=0.5')
    print(f'  Correlation network with minCorrelation=0.5 - Status: {response.status_code}')
    if response.status_code == 200:
        data = response.json()
        edges = data.get('data', {}).get('edges', [])
        print(f'  Edges returned: {len(edges)}')
    print()

def test_all_endpoints():
    """测试所有可视化API端点"""
    print('>>> Starting Visualization API tests...')
    print('=' * 60)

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
    test_network_topology()
    test_correlation_network()
    test_expression_heatmap()
    test_with_parameters()

    print('=' * 60)
    print('[OK] Visualization API tests completed!')
    print()
    print('API Endpoints Summary:')
    print('1. GET http://localhost:8000/api/cerna/network/topology/')
    print('2. GET http://localhost:8000/api/cerna/network/correlation/')
    print('3. GET http://localhost:8000/api/cerna/expression/heatmap/')
    print()
    print('Available parameters:')
    print('  - species: 物种筛选 (e.g., species=Human)')
    print('  - tissue: 组织筛选 (e.g., tissue=Liver)')
    print('  - minCorrelation: 最小相关性阈值 (e.g., minCorrelation=0.5)')
    print('  - format: 热图数据格式 (e.g., format=matrix or format=object)')

if __name__ == '__main__':
    test_all_endpoints()