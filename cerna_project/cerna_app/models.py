from django.db import models

# ceRNAxis数据库记录表
class DatabaseRecord(models.Model):
    gene_symbol = models.CharField(max_length=50, verbose_name='基因符号')
    gene_name = models.CharField(max_length=200, blank=True, null=True, verbose_name='基因名称')
    species = models.CharField(max_length=50, verbose_name='物种')
    tissue = models.CharField(max_length=100, verbose_name='组织')
    expression_level = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='表达水平')
    interaction_count = models.IntegerField(verbose_name='交互数量')
    database_source = models.CharField(max_length=50, verbose_name='数据库来源')
    publication_count = models.IntegerField(default=0, verbose_name='文献数量')
    last_updated = models.DateField(verbose_name='最后更新日期')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        verbose_name = 'ceRNAxis数据库记录'
        verbose_name_plural = 'ceRNAxis数据库记录'
        indexes = [
            models.Index(fields=['gene_symbol']),
            models.Index(fields=['species']),
            models.Index(fields=['tissue']),
            models.Index(fields=['database_source']),
        ]
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.gene_symbol} ({self.species})'


# ceRNA互作数据表（核心）- 符合开发规范要求
class CERNAxis(models.Model):
    # 规范要求字段：miRNA、ceRNA、species、database、type
    mirna = models.CharField(max_length=200, verbose_name='miRNA名称', db_index=True)
    cerna = models.CharField(max_length=200, verbose_name='ceRNA名称', db_index=True)
    species = models.CharField(max_length=100, default='Human', verbose_name='物种', db_index=True)
    database = models.CharField(max_length=200, verbose_name='数据库来源', blank=True, null=True, db_index=True)

    # type字段（规范要求） - 直接存储原始type值
    cerna_type = models.CharField(max_length=50, verbose_name='ceRNA类型')

    # 额外字段（保留现有功能）
    disease = models.CharField(max_length=100, blank=True, null=True, verbose_name='疾病类型')
    binding_score = models.FloatField(verbose_name='结合得分', blank=True, null=True)
    regulate_type_choices = [
        ('正向调控', '正向调控'),
        ('负向调控', '负向调控'),
        ('unknown', '未知'),
    ]
    regulate_type = models.CharField(max_length=10, choices=regulate_type_choices, default='unknown', verbose_name='调控类型')
    reference = models.CharField(max_length=200, blank=True, null=True, verbose_name='参考文献')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        verbose_name = 'ceRNA互作数据'
        verbose_name_plural = 'ceRNA互作数据'
        ordering = ['-create_time']
        # 复合索引以提高查询性能
        indexes = [
            models.Index(fields=['mirna', 'cerna']),
            models.Index(fields=['species', 'database']),
        ]

    def __str__(self):
        return f'{self.mirna} - {self.cerna} ({self.species})'

# ceRNA表达量表
class CERNAExpression(models.Model):
    cerna_axis = models.ForeignKey(CERNAxis, on_delete=models.CASCADE, verbose_name='关联调控轴')
    sample_name = models.CharField(max_length=50, verbose_name='样本名称')
    mirna_expression = models.FloatField(verbose_name='miRNA表达量')
    cerna_expression = models.FloatField(verbose_name='ceRNA表达量')
    correlation = models.FloatField(blank=True, null=True, verbose_name='Pearson相关系数')

    class Meta:
        verbose_name = 'ceRNA表达量'
        verbose_name_plural = 'ceRNA表达量'

    def __str__(self):
        return f'{self.cerna_axis} - {self.sample_name}'