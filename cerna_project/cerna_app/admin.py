from django.contrib import admin
from .models import CERNAxis, CERNAExpression

# 注册ceRNA调控轴
@admin.register(CERNAxis)
class CERNAxisAdmin(admin.ModelAdmin):
    list_display = ('id', 'mirna', 'cerna', 'cerna_type', 'disease', 'binding_score')
    search_fields = ('mirna', 'cerna', 'disease')
    list_filter = ('cerna_type', 'species', 'regulate_type')

# 注册ceRNA表达量
@admin.register(CERNAExpression)
class CERNAExpressionAdmin(admin.ModelAdmin):
    list_display = ('id', 'cerna_axis', 'sample_name', 'mirna_expression', 'cerna_expression', 'correlation')
    search_fields = ('sample_name',)
    list_filter = ('cerna_axis__mirna', 'cerna_axis__cerna')