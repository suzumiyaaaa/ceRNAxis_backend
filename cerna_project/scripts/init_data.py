import os
import django

# 初始化Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cerna_project.settings')
django.setup()

from cerna_app.models import CERNAxis, CERNAExpression, DatabaseRecord
from datetime import date

# 添加调控轴数据
axis1 = CERNAxis.objects.create(
    mirna='hsa-miR-124-3p',
    cerna='MALAT1',
    cerna_type='lncRNA',
    disease='肝癌',
    species='Human',
    binding_score=85.2,
    regulate_type='负向调控',
    reference='Nature, 2022'
)

axis2 = CERNAxis.objects.create(
    mirna='hsa-miR-124-3p',
    cerna='TP53',
    cerna_type='mRNA',
    disease='肝癌',
    species='Human',
    binding_score=78.5,
    regulate_type='负向调控',
    reference='Cell, 2021'
)

# 添加表达量数据
CERNAExpression.objects.create(cerna_axis=axis1, sample_name='Sample1', mirna_expression=2.3, cerna_expression=8.5, correlation=-0.872)
CERNAExpression.objects.create(cerna_axis=axis1, sample_name='Sample2', mirna_expression=3.1, cerna_expression=7.2, correlation=-0.872)
CERNAExpression.objects.create(cerna_axis=axis1, sample_name='Sample3', mirna_expression=1.8, cerna_expression=9.1, correlation=-0.872)
CERNAExpression.objects.create(cerna_axis=axis1, sample_name='Sample4', mirna_expression=4.2, cerna_expression=6.8, correlation=-0.872)
CERNAExpression.objects.create(cerna_axis=axis1, sample_name='Sample5', mirna_expression=2.9, cerna_expression=7.9, correlation=-0.872)

# 添加ceRNAxis数据库测试数据
DatabaseRecord.objects.create(
    gene_symbol='GENE001',
    gene_name='Gene Name 1',
    species='Human',
    tissue='Liver',
    expression_level=45.67,
    interaction_count=23,
    database_source='NCBI',
    publication_count=12,
    last_updated=date(2024, 3, 1)
)

DatabaseRecord.objects.create(
    gene_symbol='GENE002',
    gene_name='Gene Name 2',
    species='Mouse',
    tissue='Brain',
    expression_level=78.90,
    interaction_count=45,
    database_source='Ensembl',
    publication_count=8,
    last_updated=date(2024, 2, 15)
)

DatabaseRecord.objects.create(
    gene_symbol='GENE003',
    gene_name='Gene Name 3',
    species='Human',
    tissue='Heart',
    expression_level=32.15,
    interaction_count=18,
    database_source='UCSC',
    publication_count=5,
    last_updated=date(2024, 1, 20)
)

DatabaseRecord.objects.create(
    gene_symbol='GENE004',
    gene_name='Gene Name 4',
    species='Rat',
    tissue='Kidney',
    expression_level=65.43,
    interaction_count=32,
    database_source='NCBI',
    publication_count=15,
    last_updated=date(2024, 3, 5)
)

DatabaseRecord.objects.create(
    gene_symbol='GENE005',
    gene_name='Gene Name 5',
    species='Human',
    tissue='Lung',
    expression_level=54.21,
    interaction_count=28,
    database_source='Ensembl',
    publication_count=9,
    last_updated=date(2024, 2, 28)
)

print('测试数据添加成功！')