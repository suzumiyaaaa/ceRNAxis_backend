from rest_framework import serializers
from .models import CERNAxis, CERNAExpression, DatabaseRecord

# ceRNAxis数据库记录序列化
class DatabaseRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = DatabaseRecord
        fields = '__all__'
        read_only_fields = ('id', 'created_at')

# ceRNA互作数据序列化（符合规范要求字段：miRNA、ceRNA、species、database、type）
class CERNAxisSerializer(serializers.ModelSerializer):
    class Meta:
        model = CERNAxis
        fields = '__all__'
        read_only_fields = ('id', 'create_time')

# ceRNA表达量序列化
class CERNAExpressionSerializer(serializers.ModelSerializer):
    class Meta:
        model = CERNAExpression
        fields = '__all__'

# 可视化数据序列化（适配前端格式）
class VisualDataSerializer(serializers.Serializer):
    # 调控网络数据
    network = serializers.DictField()
    # 表达量热图数据
    heatmap = serializers.DictField()
    # 相关性分析数据
    correlation = serializers.DictField()
    # 原始数据
    axis = CERNAxisSerializer(many=True)
    expression = CERNAExpressionSerializer(many=True)