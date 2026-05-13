"""
创建ceRNAxis数据库测试数据脚本
运行此脚本可以创建大量的测试数据，用于API开发和测试。
"""

import os
import django
from datetime import date, timedelta
import random

# 初始化Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cerna_project.settings')
django.setup()

from cerna_app.models import DatabaseRecord

def create_test_data(num_records=100):
    """创建测试数据"""

    # 可选的字段值
    species_list = ['Human', 'Mouse', 'Rat', 'Monkey', 'Zebrafish']
    tissues_list = ['Liver', 'Brain', 'Heart', 'Kidney', 'Lung', 'Spleen', 'Pancreas', 'Muscle']
    database_sources = ['NCBI', 'Ensembl', 'UCSC', 'RefSeq', 'GeneCards']

    # 创建测试数据
    records_created = 0
    for i in range(1, num_records + 1):
        # 生成随机数据
        gene_symbol = f'GENE{i:04d}'
        gene_name = f'Gene {i}'
        species = random.choice(species_list)
        tissue = random.choice(tissues_list)
        expression_level = random.uniform(10.0, 100.0)
        interaction_count = random.randint(5, 50)
        database_source = random.choice(database_sources)
        publication_count = random.randint(1, 20)

        # 生成随机日期（过去365天内）
        days_ago = random.randint(1, 365)
        last_updated = date.today() - timedelta(days=days_ago)

        # 创建记录
        try:
            DatabaseRecord.objects.create(
                gene_symbol=gene_symbol,
                gene_name=gene_name,
                species=species,
                tissue=tissue,
                expression_level=expression_level,
                interaction_count=interaction_count,
                database_source=database_source,
                publication_count=publication_count,
                last_updated=last_updated
            )
            records_created += 1

            if i % 10 == 0:
                print(f'Created {i} records...')

        except Exception as e:
            print(f'Error creating record {i}: {e}')

    print(f'\nSuccessfully created {records_created} test records!')

    # 打印统计信息
    print('\nDatabase Statistics:')
    total = DatabaseRecord.objects.count()
    print(f'Total records: {total}')

    for species in species_list:
        count = DatabaseRecord.objects.filter(species=species).count()
        print(f'  {species}: {count} records')

    print('\nTest API endpoints:')
    print('1. GET http://localhost:8000/api/cerna/database/records?page=1&pageSize=10')
    print('2. GET http://localhost:8000/api/cerna/database/statistics')
    print('3. GET http://localhost:8000/api/cerna/database/filter-options')
    print('4. GET http://localhost:8000/api/cerna/database/export?format=csv')

def clear_all_data():
    """清除所有数据（谨慎使用）"""
    confirm = input('⚠️  Are you sure you want to delete ALL DatabaseRecord data? (yes/no): ')
    if confirm.lower() == 'yes':
        count, _ = DatabaseRecord.objects.all().delete()
        print(f'Deleted {count} records.')
    else:
        print('Operation cancelled.')

if __name__ == '__main__':
    import sys

    if len(sys.argv) > 1:
        command = sys.argv[1]
        if command == 'clear':
            clear_all_data()
        elif command.isdigit():
            create_test_data(int(command))
        else:
            print('Usage: python create_test_data.py [count|clear]')
            print('  count: number of records to create (default: 100)')
            print('  clear: delete all records (use with caution)')
    else:
        create_test_data(100)