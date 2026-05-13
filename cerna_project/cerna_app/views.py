from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Q, Count, Min, Max
from django.db import transaction
from django.http import HttpResponse
import csv
import json
import logging
import time
from .models import CERNAxis, CERNAExpression, DatabaseRecord
from .serializers import CERNAxisSerializer, CERNAExpressionSerializer, DatabaseRecordSerializer

logger = logging.getLogger(__name__)

# ceRNA数据查询接口（适配前端可视化）
class CERNAQueryView(APIView):
    def post(self, request):
        try:
            # 获取前端传参
            mirna = request.data.get('miRNA', '')
            cerna = request.data.get('ceRNA', '')
            cerna_type = request.data.get('ceRNAtype', '')
            disease = request.data.get('disease', '')
            species = request.data.get('species', 'Human')
            database = request.data.get('database', '')  # 新增database字段查询

            # 构建查询条件
            queryset = CERNAxis.objects.all()
            if mirna:
                queryset = queryset.filter(mirna__icontains=mirna)
            if cerna:
                queryset = queryset.filter(cerna__icontains=cerna)
            if cerna_type:
                queryset = queryset.filter(cerna_type=cerna_type)
            if disease:
                queryset = queryset.filter(disease__icontains=disease)
            if species:
                queryset = queryset.filter(species=species)
            if database:
                queryset = queryset.filter(database__icontains=database)  # 新增database字段查询
            
            axis_list = list(queryset)
            if not axis_list:
                return Response({
                    'code': 200,
                    'message': '暂无匹配数据',
                    'data': {
                        'axis': [],
                        'expression': [],
                        'network': {'nodes': [], 'links': []},
                        'heatmap': {'genes': [], 'samples': [], 'expression': []},
                        'correlation': {'x': [], 'y': [], 'correlation': 0}
                    }
                }, status=status.HTTP_200_OK)

            # 查询表达量数据
            axis_ids = [axis.id for axis in axis_list]
            expression_list = list(CERNAExpression.objects.filter(cerna_axis_id__in=axis_ids))

            # 格式化可视化数据（完全适配前端ceRNAxis）
            def format_visual_data(axis, expression):
                # 1. 调控网络数据
                nodes = []
                links = []
                if axis:  # 先判断axis是否为空，避免报错
                    # 添加miRNA节点
                    for item in axis:
                        nodes.append({
                            'id': item.mirna,
                            'type': 'miRNA',
                            'bindingScore': item.binding_score
                        })
                    # 添加ceRNA节点
                    #for item in axis:
                        nodes.append({
                            'id': item.cerna,
                            'type': item.cerna_type,
                            'bindingScore': item.binding_score
                        })
                    # 添加边（调控关系）
                    links.append({
                        'source': item.mirna,
                        'target': item.cerna,
                        'bindingScore': item.binding_score
                    })

                network = {'nodes': nodes, 'links': links}

                # 2. 表达量热图数据

                heatmap = {
                    'genes': [],
                    'samples': [],
                    'expression': [[], []]  # 二维空数组，匹配前端格式
                }
                # 只有当axis和expression都有数据时，才尝试填充（否则保持空）
                if axis and expression:
                    # 取第一条轴的表达量数据
                    first_axis = axis[0]
                    # 筛选当前轴的表达量数据（用id匹配，避免属性报错）
                    first_expression = [exp for exp in expression if exp.cerna_axis.id == first_axis.id]
                    if first_expression:
                        heatmap['genes'] = [first_axis.mirna, first_axis.cerna]
                    # 即使有数据，也可强制返回空（适配你的场景）
                    # 如需恢复真实数据，注释下面两行，取消注释原有逻辑即可
                    #samples = list(set([exp.sample_name for exp in first_expression]))
                    # miRNA表达量
                    #mirna_exp = [exp.mirna_expression for exp in first_expression]
                    # ceRNA表达量
                    #cerna_exp = [exp.cerna_expression for exp in first_expression]
                    #heatmap = {
                    #    'genes': [first_axis.mirna, first_axis.cerna],
                        #'samples': samples,
                        #'expression': [mirna_exp, cerna_exp]
                    #    'samples': [],
                    #    'expression': [[], []]
                    #}
                #else:
                    #heatmap = {'genes': [], 'samples': [], 'expression': []}

                # 3. 相关性分析数据

                correlation_data = {
                    'x': [],
                    'y': [],
                    'correlation': 0.0,  # 浮点型，避免前端类型错误
                    'xLabel': '',         # 补充空标签，避免前端读取时报错
                    'yLabel': ''
                
                }
                # 只有当axis和expression都有数据时，才尝试填充（否则保持空）
                if axis and expression:
                    first_axis = axis[0]
                    first_expression = [exp for exp in expression if exp.cerna_axis.id == axis[0].id]
                    if first_expression:
                    # 即使有数据，也强制返回空（适配你的场景）
                    # 如需恢复真实数据，注释下面两行，取消注释原有逻辑即可
                        correlation_data['xLabel'] = f'{first_axis.mirna} 表达量'
                        correlation_data['yLabel'] = f'{first_axis.cerna} 表达量'

                #    correlation_data = {
                #        'x': [exp.mirna_expression for exp in first_expression],
                #        'y': [exp.cerna_expression for exp in first_expression],
                #        'correlation': first_expression[0].correlation if first_expression else 0,
                #        'xLabel': f'{axis[0].mirna} 表达量',
                #        'yLabel': f'{axis[0].cerna} 表达量'
                #    }
                #else:
                #    correlation_data = {'x': [], 'y': [], 'correlation': 0}

                return {
                    'network': network,
                    'heatmap': heatmap,
                    'correlation': correlation_data
                }

            visual_data = format_visual_data(axis_list, expression_list)

            # 构造返回数据
            response_data = {
                'code': 200,
                'message': '查询成功',
                'data': {
                    'axis': CERNAxisSerializer(axis_list, many=True).data,
                    'expression': CERNAExpressionSerializer(expression_list, many=True).data,
                    **visual_data
                }
            }

            return Response(response_data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({
                'code': 500,
                'message': f'查询失败：{str(e)}',
                'data': None
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# ceRNAxis数据库记录API
class DatabaseRecordsView(APIView):
    def get(self, request):
        try:
            # 获取查询参数
            page = int(request.query_params.get('page', 1))
            page_size = int(request.query_params.get('pageSize', 10))
            search = request.query_params.get('search', '').strip()
            species = request.query_params.get('species', '').strip()
            tissue = request.query_params.get('tissue', '').strip()
            database_source = request.query_params.get('databaseSource', '').strip()
            min_expression = request.query_params.get('minExpression')
            max_expression = request.query_params.get('maxExpression')

            # 记录查询参数用于调试
            logger.info(f"DatabaseRecordsView: page={page}, page_size={page_size}, search='{search}', species='{species}', tissue='{tissue}'")

            # 构建查询集
            queryset = DatabaseRecord.objects.all()

            # 搜索条件（在gene_symbol, gene_name, species, tissue中搜索）
            if search:
                # 支持多关键词搜索，用空格分隔
                keywords = [keyword.strip() for keyword in search.split() if keyword.strip()]

                if keywords:
                    # 为每个关键词创建Q对象
                    for keyword in keywords:
                        keyword_query = Q(
                            Q(gene_symbol__icontains=keyword) |
                            Q(gene_name__icontains=keyword) |
                            Q(species__icontains=keyword) |
                            Q(tissue__icontains=keyword)
                        )
                        queryset = queryset.filter(keyword_query)

            # 精确筛选条件
            if species:
                queryset = queryset.filter(species=species)
            if tissue:
                queryset = queryset.filter(tissue=tissue)
            if database_source:
                queryset = queryset.filter(database_source=database_source)

            # 范围筛选条件
            if min_expression:
                queryset = queryset.filter(expression_level__gte=float(min_expression))
            if max_expression:
                queryset = queryset.filter(expression_level__lte=float(max_expression))

            # 计算总数
            total = queryset.count()

            # 分页
            start = (page - 1) * page_size
            end = start + page_size
            records = queryset[start:end]

            # 序列化数据
            serializer = DatabaseRecordSerializer(records, many=True)

            # 构建响应数据
            response_data = {
                'success': True,
                'message': 'Success',
                'data': {
                    'data': serializer.data,
                    'total': total,
                    'page': page,
                    'pageSize': page_size
                }
            }

            return Response(response_data, status=status.HTTP_200_OK)

        except ValueError as e:
            return Response({
                'success': False,
                'message': f'参数错误: {str(e)}',
                'data': None
            }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({
                'success': False,
                'message': f'服务器错误: {str(e)}',
                'data': None
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# 数据库统计信息API
class DatabaseStatisticsView(APIView):
    def get(self, request):
        try:
            # 获取统计信息 - 从CERNAxis模型获取ceRNA互作数据
            total_records = CERNAxis.objects.count()

            # 获取最后更新时间 - 使用最新的create_time
            last_updated_record = CERNAxis.objects.order_by('-create_time').first()
            last_updated = last_updated_record.create_time.date() if last_updated_record else None

            response_data = {
                'success': True,
                'message': 'Success',
                'data': {
                    'totalRecords': total_records,
                    'lastUpdated': last_updated
                }
            }

            return Response(response_data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({
                'success': False,
                'message': f'服务器错误: {str(e)}',
                'data': None
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# 筛选器选项API
class DatabaseFilterOptionsView(APIView):
    def get(self, request):
        try:
            # 从CERNAxis模型获取筛选器选项
            # species: 数据库中直接存储显示值
            species_list = CERNAxis.objects.values_list('species', flat=True).distinct().order_by('species')
            mapped_species = list(species_list)

            # database: 字段包含分号分隔的多个数据库，需要拆分获取独立值
            database_values = CERNAxis.objects.values_list('database', flat=True).distinct()
            unique_databases = set()
            for db_str in database_values:
                if db_str:
                    # 拆分分号分隔的数据库名称
                    parts = [part.strip() for part in db_str.split(';') if part.strip()]
                    unique_databases.update(parts)

            # cerna_type: 数据库中直接存储显示值
            cerna_type_list = CERNAxis.objects.values_list('cerna_type', flat=True).distinct().order_by('cerna_type')
            mapped_cerna_types = list(cerna_type_list)

            # disease: 直接获取
            disease_list = CERNAxis.objects.values_list('disease', flat=True).distinct().order_by('disease')
            # 过滤空值
            disease_list = [d for d in disease_list if d]

            # regulate_type: 直接获取
            regulate_type_list = CERNAxis.objects.values_list('regulate_type', flat=True).distinct().order_by('regulate_type')

            response_data = {
                'success': True,
                'message': 'Success',
                'data': {
                    'species': list(mapped_species),
                    'databases': sorted(list(unique_databases)),
                    'cerna_types': mapped_cerna_types,
                    'diseases': list(disease_list),
                    'regulate_types': list(regulate_type_list)
                }
            }

            return Response(response_data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({
                'success': False,
                'message': f'服务器错误: {str(e)}',
                'data': None
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# 数据导出API
class DatabaseExportView(APIView):
    def get(self, request):
        try:
            # 获取查询参数
            format_type = request.query_params.get('format', 'csv').lower()
            search = request.query_params.get('search', '').strip()
            species = request.query_params.get('species', '').strip()
            tissue = request.query_params.get('tissue', '').strip()
            database_source = request.query_params.get('databaseSource', '').strip()
            min_expression = request.query_params.get('minExpression')
            max_expression = request.query_params.get('maxExpression')

            # 构建查询集（与records接口相同逻辑）
            queryset = DatabaseRecord.objects.all()

            if search:
                # 支持多关键词搜索，用空格分隔
                keywords = [keyword.strip() for keyword in search.split() if keyword.strip()]

                if keywords:
                    # 为每个关键词创建Q对象
                    for keyword in keywords:
                        keyword_query = Q(
                            Q(gene_symbol__icontains=keyword) |
                            Q(gene_name__icontains=keyword) |
                            Q(species__icontains=keyword) |
                            Q(tissue__icontains=keyword)
                        )
                        queryset = queryset.filter(keyword_query)

            if species:
                queryset = queryset.filter(species=species)
            if tissue:
                queryset = queryset.filter(tissue=tissue)
            if database_source:
                queryset = queryset.filter(database_source=database_source)

            if min_expression:
                queryset = queryset.filter(expression_level__gte=float(min_expression))
            if max_expression:
                queryset = queryset.filter(expression_level__lte=float(max_expression))

            # 获取所有数据
            records = queryset.all()

            # 根据格式返回响应
            if format_type == 'json':
                serializer = DatabaseRecordSerializer(records, many=True)
                response = HttpResponse(
                    json.dumps(serializer.data, ensure_ascii=False, indent=2),
                    content_type='application/json; charset=utf-8'
                )
                response['Content-Disposition'] = 'attachment; filename="ceRNAxis_database.json"'
                return response

            elif format_type == 'csv':
                response = HttpResponse(content_type='text/csv; charset=utf-8')
                response['Content-Disposition'] = 'attachment; filename="ceRNAxis_database.csv"'

                writer = csv.writer(response)
                # 写入表头
                writer.writerow([
                    'id', 'gene_symbol', 'gene_name', 'species', 'tissue',
                    'expression_level', 'interaction_count', 'database_source',
                    'publication_count', 'last_updated', 'created_at'
                ])
                # 写入数据
                for record in records:
                    writer.writerow([
                        record.id, record.gene_symbol, record.gene_name or '',
                        record.species, record.tissue, float(record.expression_level),
                        record.interaction_count, record.database_source,
                        record.publication_count, record.last_updated,
                        record.created_at
                    ])
                return response

            elif format_type == 'tsv':
                response = HttpResponse(content_type='text/tab-separated-values; charset=utf-8')
                response['Content-Disposition'] = 'attachment; filename="ceRNAxis_database.tsv"'

                writer = csv.writer(response, delimiter='\t')
                writer.writerow([
                    'id', 'gene_symbol', 'gene_name', 'species', 'tissue',
                    'expression_level', 'interaction_count', 'database_source',
                    'publication_count', 'last_updated', 'created_at'
                ])
                for record in records:
                    writer.writerow([
                        record.id, record.gene_symbol, record.gene_name or '',
                        record.species, record.tissue, float(record.expression_level),
                        record.interaction_count, record.database_source,
                        record.publication_count, record.last_updated,
                        record.created_at
                    ])
                return response

            else:
                return Response({
                    'success': False,
                    'message': f'不支持的格式: {format_type}，支持的格式: csv, json, tsv',
                    'data': None
                }, status=status.HTTP_400_BAD_REQUEST)

        except ValueError as e:
            return Response({
                'success': False,
                'message': f'参数错误: {str(e)}',
                'data': None
            }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({
                'success': False,
                'message': f'服务器错误: {str(e)}',
                'data': None
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)# 网络拓扑图API（适配前端可视化模块）
class NetworkTopologyView(APIView):
    def get(self, request):
        try:
            # 记录请求日志，用于调试频繁调用问题
            logger.info(f"NetworkTopologyView called - path: {request.path}, params: {request.GET.dict()}, user-agent: {request.META.get('HTTP_USER_AGENT', 'Unknown')}")

            # 获取查询参数
            species = request.query_params.get('species', '').strip()
            tissue = request.query_params.get('tissue', '').strip()
            dataset = request.query_params.get('dataset', '').strip()

            # 构建查询集
            queryset = CERNAxis.objects.all()

            if species:
                queryset = queryset.filter(species=species)
            if tissue:
                # 注意：CERNAxis模型没有tissue字段，可能需要从关联的DatabaseRecord获取
                # 这里先实现基本筛选
                pass
            if dataset:
                # 数据集筛选逻辑，根据需求实现
                pass

            # 获取数据
            axis_list = list(queryset)

            # 构建网络拓扑数据
            nodes = []
            edges = []
            node_ids = set()

            # 初始化基因表达映射（即使没有数据也要初始化）
            gene_expression_map = {}

            # 批量获取所有相关表达数据以提高性能
            if axis_list:
                axis_ids = [axis.id for axis in axis_list]
                # 获取所有相关表达数据
                all_expressions = CERNAExpression.objects.filter(cerna_axis_id__in=axis_ids)

                # 构建基因到表达值的映射
                for exp in all_expressions:
                    axis = exp.cerna_axis
                    # miRNA表达
                    if axis.mirna not in gene_expression_map:
                        gene_expression_map[axis.mirna] = {'values': [], 'type': 'miRNA'}
                    gene_expression_map[axis.mirna]['values'].append(exp.mirna_expression)

                    # ceRNA表达
                    if axis.cerna not in gene_expression_map:
                        gene_expression_map[axis.cerna] = {'values': [], 'type': axis.cerna_type}
                    gene_expression_map[axis.cerna]['values'].append(exp.cerna_expression)

            for axis in axis_list:
                # miRNA节点
                if axis.mirna not in node_ids:
                    # 计算平均表达量
                    expression_value = 0.0
                    if axis.mirna in gene_expression_map:
                        values = gene_expression_map[axis.mirna]['values']
                        if values:
                            expression_value = sum(values) / len(values)

                    nodes.append({
                        "id": axis.mirna,
                        "type": "miRNA",
                        "name": axis.mirna,
                        "expression": expression_value
                    })
                    node_ids.add(axis.mirna)

                # ceRNA节点
                if axis.cerna not in node_ids:
                    # 计算平均表达量
                    expression_value = 0.0
                    if axis.cerna in gene_expression_map:
                        values = gene_expression_map[axis.cerna]['values']
                        if values:
                            expression_value = sum(values) / len(values)

                    nodes.append({
                        "id": axis.cerna,
                        "type": axis.cerna_type,  # lncRNA, circRNA, mRNA
                        "name": axis.cerna,
                        "expression": expression_value
                    })
                    node_ids.add(axis.cerna)

                # 边（调控关系）
                edge_type = "sponge"  # 默认海绵吸附关系
                if axis.regulate_type == "负向调控":
                    edge_type = "inhibition"
                elif axis.regulate_type == "正向调控":
                    edge_type = "activation"

                edges.append({
                    "source": axis.mirna,
                    "target": axis.cerna,
                    "type": edge_type,
                    "strength": float(axis.binding_score) / 100.0  # 归一化到0-1
                })

            # 如果没有数据，返回空结构但仍保持success: true
            response_data = {
                "success": True,
                "data": {
                    "nodes": nodes,
                    "edges": edges
                }
            }

            response = Response(response_data, status=status.HTTP_200_OK)
            # 添加缓存控制头，减少不必要的重复请求
            response['Cache-Control'] = 'public, max-age=60, stale-while-revalidate=30'  # 缓存60秒，允许在后台验证时继续使用旧数据30秒
            response['Expires'] = '60'  # 60秒后过期
            logger.info(f"NetworkTopologyView returning {len(nodes)} nodes, {len(edges)} edges")
            return response

        except Exception as e:
            return Response({
                "success": False,
                "message": f"查询失败：{str(e)}",
                "data": None
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# 基因相关性网络API
class CorrelationNetworkView(APIView):
    def get(self, request):
        try:
            # 记录请求日志，用于调试频繁调用问题
            logger.info(f"CorrelationNetworkView called - path: {request.path}, params: {request.GET.dict()}, user-agent: {request.META.get('HTTP_USER_AGENT', 'Unknown')}")

            # 获取查询参数
            species = request.query_params.get('species', '').strip()
            tissue = request.query_params.get('tissue', '').strip()
            dataset = request.query_params.get('dataset', '').strip()
            min_correlation = request.query_params.get('minCorrelation')

            # 构建查询集
            queryset = CERNAxis.objects.all()

            if species:
                queryset = queryset.filter(species=species)

            axis_list = list(queryset)

            # 构建相关性网络数据
            nodes = []
            edges = []
            node_ids = set()

            # 批量获取所有表达数据以提高性能
            axis_expressions_map = {}
            correlation_map = {}

            if axis_list:
                axis_ids = [axis.id for axis in axis_list]
                # 批量获取所有相关表达数据
                all_expressions = CERNAExpression.objects.filter(cerna_axis_id__in=axis_ids)

                # 构建映射：axis_id -> [expressions]
                for exp in all_expressions:
                    axis_id = exp.cerna_axis_id
                    if axis_id not in axis_expressions_map:
                        axis_expressions_map[axis_id] = []
                    axis_expressions_map[axis_id].append(exp)

                    # 记录相关性
                    if exp.correlation is not None:
                        correlation_map[axis_id] = exp.correlation

            for axis in axis_list:
                expressions = axis_expressions_map.get(axis.id, [])

                # 添加miRNA节点
                if axis.mirna not in node_ids:
                    # 计算平均表达量
                    mirna_exprs = [exp.mirna_expression for exp in expressions]
                    avg_mirna_expr = sum(mirna_exprs) / len(mirna_exprs) if mirna_exprs else 0.0

                    nodes.append({
                        "id": axis.mirna,
                        "name": axis.mirna,
                        "type": "miRNA",
                        "expression": avg_mirna_expr
                    })
                    node_ids.add(axis.mirna)

                # 添加ceRNA节点
                if axis.cerna not in node_ids:
                    # 计算平均表达量
                    cerna_exprs = [exp.cerna_expression for exp in expressions]
                    avg_cerna_expr = sum(cerna_exprs) / len(cerna_exprs) if cerna_exprs else 0.0

                    # 确定基因类型
                    gene_type = axis.cerna_type
                    if gene_type == "mRNA":
                        gene_type = "protein_coding"  # 更具体的类型

                    nodes.append({
                        "id": axis.cerna,
                        "name": axis.cerna,
                        "type": gene_type,
                        "expression": avg_cerna_expr
                    })
                    node_ids.add(axis.cerna)

                # 添加相关性边（如果存在相关性数据）
                if axis.id in correlation_map:
                    correlation = correlation_map[axis.id]

                    # 应用最小相关性阈值筛选
                    if min_correlation:
                        try:
                            min_corr_val = float(min_correlation)
                            if abs(correlation) < min_corr_val:
                                continue
                        except ValueError:
                            pass

                    # 确定相关性类型
                    corr_type = "positive" if correlation >= 0 else "negative"

                    edges.append({
                        "source": axis.mirna,
                        "target": axis.cerna,
                        "correlation": correlation,
                        "strength": abs(correlation),
                        "type": corr_type
                    })

            response_data = {
                "success": True,
                "data": {
                    "nodes": nodes,
                    "edges": edges
                }
            }

            response = Response(response_data, status=status.HTTP_200_OK)
            # 添加缓存控制头，减少不必要的重复请求
            response['Cache-Control'] = 'public, max-age=60, stale-while-revalidate=30'  # 缓存60秒，允许在后台验证时继续使用旧数据30秒
            response['Expires'] = '60'  # 60秒后过期
            logger.info(f"CorrelationNetworkView returning {len(nodes)} nodes, {len(edges)} edges")
            return response

        except Exception as e:
            return Response({
                "success": False,
                "message": f"查询失败：{str(e)}",
                "data": None
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# 表达谱热图API
class ExpressionHeatmapView(APIView):
    def get(self, request):
        try:
            # 记录请求日志，用于调试频繁调用问题
            logger.info(f"ExpressionHeatmapView called - path: {request.path}, params: {request.GET.dict()}, user-agent: {request.META.get('HTTP_USER_AGENT', 'Unknown')}")

            # 获取查询参数
            species = request.query_params.get('species', '').strip()
            tissue = request.query_params.get('tissue', '').strip()
            dataset = request.query_params.get('dataset', '').strip()
            gene_set = request.query_params.get('geneSet', '').strip()
            format_type = request.query_params.get('format', 'matrix')  # matrix或object

            # 构建查询集
            queryset = CERNAxis.objects.all()

            if species:
                queryset = queryset.filter(species=species)

            axis_list = list(queryset)

            # 如果没有数据，返回空结构
            if not axis_list:
                if format_type == "matrix":
                    response_data = {
                        "success": True,
                        "data": {
                            "genes": [],
                            "samples": [],
                            "expression": []
                        }
                    }
                else:
                    response_data = {
                        "success": True,
                        "data": {
                            "genes": [],
                            "samples": [],
                            "expressionData": []
                        }
                    }
                response = Response(response_data, status=status.HTTP_200_OK)
                # 添加缓存控制头，减少不必要的重复请求
                response['Cache-Control'] = 'public, max-age=60, stale-while-revalidate=30'  # 缓存60秒
                response['Expires'] = '60'  # 60秒后过期
                logger.info(f"ExpressionHeatmapView returning empty data (no axis found)")
                return response

            # 获取第一个调控轴的数据（简化实现）
            first_axis = axis_list[0]
            expressions = CERNAExpression.objects.filter(cerna_axis=first_axis)

            # 构建基因列表
            genes = [first_axis.mirna, first_axis.cerna]

            # 构建样本列表
            samples = list(set([exp.sample_name for exp in expressions]))
            samples.sort()

            if format_type == "matrix":
                # 矩阵格式
                expression_matrix = []

                # 创建样本到表达式对象的映射（每个样本最多一个表达式对象）
                sample_to_exp = {}
                for exp in expressions:
                    if exp.sample_name not in sample_to_exp:
                        sample_to_exp[exp.sample_name] = exp
                    # 如果同一样本有多个表达式记录，取第一个（理论上不应发生）

                # miRNA表达量行
                mirna_row = []
                # ceRNA表达量行
                cerna_row = []
                for sample in samples:
                    exp = sample_to_exp.get(sample)
                    if exp:
                        mirna_row.append(exp.mirna_expression)
                        cerna_row.append(exp.cerna_expression)
                    else:
                        mirna_row.append(0.0)
                        cerna_row.append(0.0)
                expression_matrix.append(mirna_row)
                expression_matrix.append(cerna_row)

                response_data = {
                    "success": True,
                    "data": {
                        "genes": genes,
                        "samples": samples,
                        "expression": expression_matrix
                    }
                }

            else:
                # 对象数组格式
                expression_data = []

                for exp in expressions:
                    # miRNA表达数据点
                    expression_data.append({
                        "gene": first_axis.mirna,
                        "sample": exp.sample_name,
                        "value": exp.mirna_expression
                    })
                    # ceRNA表达数据点
                    expression_data.append({
                        "gene": first_axis.cerna,
                        "sample": exp.sample_name,
                        "value": exp.cerna_expression
                    })

                response_data = {
                    "success": True,
                    "data": {
                        "genes": genes,
                        "samples": samples,
                        "expressionData": expression_data
                    }
                }

            return Response(response_data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({
                "success": False,
                "message": f"查询失败：{str(e)}",
                "data": None
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# ceRNA数据导入API（支持文件上传+批量入库）
class CERNAxisImportView(APIView):
    """
    数据导入接口，支持CSV文件上传和批量入库
    规范要求：分批插入，每批1000-5000条，避免一次性加载100万条数据到内存
    """

    def post(self, request):
        try:
            # 检查是否有文件上传
            if 'file' not in request.FILES:
                return Response({
                    'success': False,
                    'message': '请上传CSV文件',
                    'data': None
                }, status=status.HTTP_400_BAD_REQUEST)

            uploaded_file = request.FILES['file']

            # 检查文件类型
            if not uploaded_file.name.lower().endswith('.csv'):
                return Response({
                    'success': False,
                    'message': '仅支持CSV格式文件',
                    'data': None
                }, status=status.HTTP_400_BAD_REQUEST)

            # 解析CSV文件
            import csv
            import io

            # 读取文件内容
            file_content = uploaded_file.read().decode('utf-8')
            csv_reader = csv.DictReader(io.StringIO(file_content))

            # 检查必要字段
            required_columns = ['miRNA', 'ceRNA', 'species', 'database', 'type']
            if csv_reader.fieldnames is None:
                return Response({
                    'success': False,
                    'message': 'CSV文件格式错误，无法读取表头',
                    'data': None
                }, status=status.HTTP_400_BAD_REQUEST)

            missing_columns = [col for col in required_columns if col not in csv_reader.fieldnames]
            if missing_columns:
                return Response({
                    'success': False,
                    'message': f'CSV文件缺少必要字段: {", ".join(missing_columns)}',
                    'data': None
                }, status=status.HTTP_400_BAD_REQUEST)

            # 分批处理
            batch_size = 3000  # 规范要求1000-5000条
            batch = []
            total_imported = 0
            total_skipped = 0

            # 字段长度限制
            FIELD_MAX_LENGTHS = {
                'mirna': 200,
                'cerna': 200,
                'species': 100,
                'database': 200,
                'cerna_type': 30,
                'disease': 100,
                'reference': 200,
            }

            def truncate_field(value, max_length):
                if len(value) > max_length:
                    return value[:max_length]
                return value

            def map_csv_row(row):
                """映射CSV行到CERNAxis模型字段"""
                # 清洗字段
                mirna = row.get('miRNA', '').strip()
                cerna = row.get('ceRNA', '').strip()
                species = row.get('species', '').strip()
                database = row.get('database', '').strip()
                type_ = row.get('type', '').strip()

                # 跳过空值行（必须包含miRNA和ceRNA）
                if not mirna or not cerna:
                    return None

                # 映射species：Homo sapiens → Human
                species_mapped = 'Human' if species == 'Homo sapiens' else species

                # 映射cerna_type
                cerna_type = 'other'  # 默认值
                if type_:
                    type_lower = type_.lower()
                    if 'lncrna' in type_lower or '长链非编码rna' in type_lower:
                        cerna_type = 'lncRNA'
                    elif 'circrna' in type_lower or '环状rna' in type_lower:
                        cerna_type = 'circRNA'
                    elif 'mrna' in type_lower or '信使rna' in type_lower:
                        cerna_type = 'mRNA'
                    elif 'pseudogene' in type_lower or '假基因' in type_lower:
                        cerna_type = 'pseudogene'

                # 处理可选字段
                disease = row.get('disease', '').strip()
                binding_score_str = row.get('binding_score', '').strip()
                regulate_type = row.get('regulate_type', 'unknown').strip()
                reference = row.get('reference', '').strip()

                # 转换binding_score
                binding_score = None
                if binding_score_str:
                    try:
                        binding_score = float(binding_score_str)
                    except ValueError:
                        binding_score = None

                # 截断字段长度
                mirna = truncate_field(mirna, FIELD_MAX_LENGTHS['mirna'])
                cerna = truncate_field(cerna, FIELD_MAX_LENGTHS['cerna'])
                species_mapped = truncate_field(species_mapped, FIELD_MAX_LENGTHS['species'])
                database = truncate_field(database, FIELD_MAX_LENGTHS['database'])
                cerna_type = truncate_field(cerna_type, FIELD_MAX_LENGTHS['cerna_type'])
                disease = truncate_field(disease, FIELD_MAX_LENGTHS['disease']) if disease else None
                reference = truncate_field(reference, FIELD_MAX_LENGTHS['reference']) if reference else None

                # 创建模型实例
                return CERNAxis(
                    mirna=mirna,
                    cerna=cerna,
                    species=species_mapped,
                    database=database,
                    cerna_type=cerna_type,
                    disease=disease,
                    binding_score=binding_score,
                    regulate_type=regulate_type,
                    reference=reference
                )

            # 开始批量导入
            with transaction.atomic():
                for _, row in enumerate(csv_reader):
                    cerna_obj = map_csv_row(row)

                    if cerna_obj is None:
                        total_skipped += 1
                        continue

                    batch.append(cerna_obj)

                    # 达到批量大小，执行批量插入
                    if len(batch) >= batch_size:
                        CERNAxis.objects.bulk_create(batch, ignore_conflicts=True)
                        total_imported += len(batch)
                        batch = []

                # 插入剩余数据
                if batch:
                    CERNAxis.objects.bulk_create(batch, ignore_conflicts=True)
                    total_imported += len(batch)

            # 返回导入结果
            return Response({
                'success': True,
                'message': f'数据导入成功，共导入{total_imported}条记录，跳过{total_skipped}条无效记录',
                'data': {
                    'imported': total_imported,
                    'skipped': total_skipped
                }
            }, status=status.HTTP_200_OK)

        except Exception as e:
            logger.error(f'数据导入失败: {str(e)}')
            return Response({
                'success': False,
                'message': f'数据导入失败: {str(e)}',
                'data': None
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# ceRNA数据查询API（支持分页、多条件筛选、全字段关键词检索）
class CERNAxisQueryView(APIView):
    """
    数据查询接口，支持：
    1. 分页（page+pageSize参数）
    2. 多条件筛选
    3. 全字段关键词检索
    """

    def get(self, request):
        try:
            # 获取查询参数
            page = int(request.query_params.get('page', 1))
            page_size = int(request.query_params.get('pageSize', 50))
            search = request.query_params.get('search', '').strip()

            # 精确筛选参数
            mirna = request.query_params.get('mirna', '').strip()
            cerna = request.query_params.get('cerna', '').strip()
            species = request.query_params.get('species', '').strip()
            database = request.query_params.get('database', '').strip()
            cerna_type = request.query_params.get('cerna_type', '').strip()
            disease = request.query_params.get('disease', '').strip()

            # 范围筛选参数
            min_binding_score = request.query_params.get('min_binding_score')
            max_binding_score = request.query_params.get('max_binding_score')

            # 构建查询集
            queryset = CERNAxis.objects.all().order_by('-create_time', 'id')

            # 全字段关键词检索（支持多关键词）
            if search:
                keywords = [keyword.strip() for keyword in search.split() if keyword.strip()]
                if keywords:
                    # 为每个关键词创建Q对象，在所有字段中搜索
                    for keyword in keywords:
                        keyword_query = Q(
                            Q(mirna__icontains=keyword) |
                            Q(cerna__icontains=keyword) |
                            Q(species__icontains=keyword) |
                            Q(database__icontains=keyword) |
                            Q(cerna_type__icontains=keyword) |
                            Q(disease__icontains=keyword) |
                            Q(regulate_type__icontains=keyword) |
                            Q(reference__icontains=keyword)
                        )
                        queryset = queryset.filter(keyword_query)

            # 精确筛选条件
            if mirna:
                queryset = queryset.filter(mirna__icontains=mirna)
            if cerna:
                queryset = queryset.filter(cerna__icontains=cerna)
            if species:
                # 数据库中直接存储显示值，无需映射
                queryset = queryset.filter(species=species)
            if database:
                # 支持多选：分号分隔的数据库名称，使用AND查询（字段必须包含所有选定的数据库）
                db_terms = [term.strip() for term in database.split(';') if term.strip()]
                for term in db_terms:
                    queryset = queryset.filter(database__icontains=term)
            if cerna_type:
                # 支持多选：分号分隔的ceRNA类型，使用AND查询（匹配同时包含所有选中类型的记录）
                type_terms = [term.strip() for term in cerna_type.split(';') if term.strip()]
                for term in type_terms:
                    queryset = queryset.filter(cerna_type__icontains=term)
            if disease:
                queryset = queryset.filter(disease__icontains=disease)

            # 范围筛选条件
            if min_binding_score:
                try:
                    queryset = queryset.filter(binding_score__gte=float(min_binding_score))
                except ValueError:
                    pass
            if max_binding_score:
                try:
                    queryset = queryset.filter(binding_score__lte=float(max_binding_score))
                except ValueError:
                    pass

            # 计算总数
            total = queryset.count()

            # 分页
            start = (page - 1) * page_size
            end = start + page_size
            records = queryset[start:end]

            # 序列化数据
            serializer = CERNAxisSerializer(records, many=True)

            # 构建响应数据
            response_data = {
                'success': True,
                'message': '查询成功',
                'data': {
                    'data': serializer.data,
                    'total': total,
                    'page': page,
                    'pageSize': page_size,
                    'totalPages': (total + page_size - 1) // page_size  # 计算总页数
                }
            }

            return Response(response_data, status=status.HTTP_200_OK)

        except ValueError as e:
            return Response({
                'success': False,
                'message': f'参数错误: {str(e)}',
                'data': None
            }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f'数据查询失败: {str(e)}')
            return Response({
                'success': False,
                'message': f'服务器错误: {str(e)}',
                'data': None
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# ==================== 可视化图开发规范接口 ====================

# 接口1：节点搜索接口
class NodeSearchView(APIView):
    """
    节点搜索接口
    功能：根据节点ID/名称模糊搜索，返回匹配的节点列表（含节点类型、基础属性）
    规范要求：为source_node/target_node/node_name建立联合索引，避免全表扫描
    """

    def get(self, request):
        try:
            # 获取请求参数
            search_key = request.query_params.get('search_key', '').strip()
            node_type = request.query_params.get('node_type', '').strip()  # 可选，筛选节点类型：miRNA/mRNA/lncRNA

            # 参数校验
            if not search_key:
                return Response({
                    'code': 400,
                    'data': [],
                    'msg': '搜索关键词不能为空'
                }, status=status.HTTP_400_BAD_REQUEST)

            # 从CERNAxis表中获取所有唯一的miRNA和ceRNA作为节点
            # 构建Q查询：在miRNA或ceRNA字段中搜索
            from django.db.models import Q
            queryset = CERNAxis.objects.filter(
                Q(mirna__icontains=search_key) | Q(cerna__icontains=search_key)
            )

            # 按节点类型筛选
            if node_type:
                # 映射节点类型到模型字段
                if node_type.lower() == 'mirna':
                    queryset = queryset.filter(mirna__icontains=search_key)
                else:
                    # 对于ceRNA类型（mRNA/lncRNA/circRNA等），需要匹配cerna_type字段
                    queryset = queryset.filter(cerna__icontains=search_key, cerna_type=node_type)

            # 限制返回结果数量，避免性能问题
            queryset = queryset[:100]

            # 提取唯一节点
            nodes = []
            node_ids = set()

            for record in queryset:
                # 处理miRNA节点
                mirna_id = record.mirna
                if mirna_id not in node_ids and search_key.lower() in mirna_id.lower():
                    nodes.append({
                        'node_id': mirna_id,
                        'node_type': 'miRNA',
                        'node_name': mirna_id  # 简化处理，实际项目中可能有单独的name字段
                    })
                    node_ids.add(mirna_id)

                # 处理ceRNA节点
                cerna_id = record.cerna
                if cerna_id not in node_ids and search_key.lower() in cerna_id.lower():
                    nodes.append({
                        'node_id': cerna_id,
                        'node_type': record.cerna_type,  # lncRNA, mRNA, circRNA等
                        'node_name': cerna_id
                    })
                    node_ids.add(cerna_id)

            # 返回响应
            return Response({
                'code': 200,
                'data': nodes,
                'msg': 'success'
            }, status=status.HTTP_200_OK)

        except Exception as e:
            logger.error(f'节点搜索失败: {str(e)}')
            return Response({
                'code': 500,
                'data': [],
                'msg': f'服务器错误: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# 接口2：获取节点一级邻边接口
class FirstDegreeNeighborsView(APIView):
    """
    获取节点一级邻边接口
    功能：根据指定节点ID，查询其所有直接相邻节点+互作边（仅返回一级关系，不递归）
    优化：使用OR查询（source_node = 核心节点 OR target_node = 核心节点），并限制返回边数≤200条
    """

    def get(self, request):
        try:
            # 获取请求参数
            core_node = request.query_params.get('core_node', '').strip()
            species = request.query_params.get('species', '').strip()
            database = request.query_params.get('database', '').strip()
            cerna_type = request.query_params.get('type', '').strip()  # 规范中的type参数

            # 参数校验
            if not core_node:
                return Response({
                    'code': 400,
                    'data': {'nodes': [], 'edges': []},
                    'msg': '核心节点ID不能为空'
                }, status=status.HTTP_400_BAD_REQUEST)

            # 构建查询：查找所有包含核心节点的关系
            # 核心节点可能出现在mirna字段（作为源节点）或cerna字段（作为目标节点）
            from django.db.models import Q
            queryset = CERNAxis.objects.filter(
                Q(mirna=core_node) | Q(cerna=core_node)
            )

            # 应用筛选条件
            if species:
                queryset = queryset.filter(species=species)
            if database:
                queryset = queryset.filter(database__icontains=database)
            if cerna_type:
                queryset = queryset.filter(cerna_type=cerna_type)

            # 限制返回边数≤200条（规范要求）
            queryset = queryset[:200]

            # 提取节点和边
            nodes = []
            edges = []
            node_ids = set()

            # 添加核心节点
            core_node_type = 'miRNA' if any(record.mirna == core_node for record in queryset) else 'ceRNA'
            nodes.append({
                'id': core_node,
                'type': core_node_type,
                'name': core_node
            })
            node_ids.add(core_node)

            for record in queryset:
                # 确定核心节点的邻居
                if record.mirna == core_node:
                    neighbor_id = record.cerna
                    neighbor_type = record.cerna_type
                    source = core_node
                    target = neighbor_id
                else:  # record.cerna == core_node
                    neighbor_id = record.mirna
                    neighbor_type = 'miRNA'
                    source = neighbor_id
                    target = core_node

                # 添加邻居节点
                if neighbor_id not in node_ids:
                    nodes.append({
                        'id': neighbor_id,
                        'type': neighbor_type,
                        'name': neighbor_id
                    })
                    node_ids.add(neighbor_id)

                # 添加边
                edges.append({
                    'source': source,
                    'target': target,
                    'species': record.species,
                    'database': record.database,
                    'type': record.cerna_type,
                    'regulate_type': record.regulate_type,
                    'binding_score': record.binding_score
                })

            return Response({
                'code': 200,
                'data': {
                    'nodes': nodes,
                    'edges': edges
                },
                'msg': 'success'
            }, status=status.HTTP_200_OK)

        except Exception as e:
            logger.error(f'获取一级邻边失败: {str(e)}')
            return Response({
                'code': 500,
                'data': {'nodes': [], 'edges': []},
                'msg': f'服务器错误: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# ==================== ceRNA 多级通路搜索接口 ====================

class PathSearchView(APIView):
    """
    ceRNA 多级通路搜索接口
    功能：查询两个 RNA 分子之间 1~max_hop 跳的所有通路
    参数：source_name, target_name, max_hop（默认3）
    返回：Cytoscape 可直接渲染的 JSON（nodes + edges + paths）
    算法：BFS 逐层扩展，在限定跳数内查找所有通路
    """

    def _determine_node_type(self, name):
        """判断节点类型：miRNA / mRNA / lncRNA / other"""
        is_mirna = CERNAxis.objects.filter(mirna=name).exists()
        if is_mirna:
            return 'miRNA'

        # 查询该节点作为 ceRNA 时的类型
        cerna_records = CERNAxis.objects.filter(cerna=name).values_list('cerna_type', flat=True).distinct()
        cerna_types = set()
        for ct in cerna_records:
            if ct:
                # cerna_type 格式: "miRNA-mRNA" / "miRNA-lncRNA" / "miRNA-mRNA;miRNA-lncRNA"
                # 精确匹配，避免 'miRNA' 子串干扰
                parts = ct.lower().replace(';', ',').split(',')
                for part in parts:
                    part = part.strip()
                    if part == 'mirna-mrna':
                        cerna_types.add('mRNA')
                    elif part == 'mirna-lncrna':
                        cerna_types.add('lncRNA')

        if 'mRNA' in cerna_types:
            return 'mRNA'
        elif 'lncRNA' in cerna_types:
            return 'lncRNA'
        elif cerna_types:
            return list(cerna_types)[0]
        return 'other'

    def _map_cerna_type(self, cerna_type_str):
        """将 cerna_type 字段值映射为节点类型
        cerna_type 格式: "miRNA-mRNA" / "miRNA-lncRNA" / "miRNA-mRNA;miRNA-lncRNA"
        注意：不能用 'mrna' in ct 简单判断，因为 'miRNA' 也包含 'mrna' 子串
        """
        if not cerna_type_str:
            return 'other'
        # 按分号拆分，精确匹配每种类型
        parts = cerna_type_str.lower().replace(';', ',').split(',')
        for part in parts:
            part = part.strip()
            if part == 'mirna-mrna':
                return 'mRNA'
            elif part == 'mirna-lncrna':
                return 'lncRNA'
        return 'other'

    def post(self, request):
        try:
            source_name = request.data.get('source_name', '').strip()
            target_name = request.data.get('target_name', '').strip()
            max_hop = int(request.data.get('max_hop', 3))

            # 参数校验
            if not source_name or not target_name:
                return Response({
                    'code': 400,
                    'message': 'source_name 和 target_name 不能为空',
                    'data': None
                }, status=status.HTTP_400_BAD_REQUEST)

            if max_hop < 1 or max_hop > 5:
                return Response({
                    'code': 400,
                    'message': 'max_hop 必须在 1~5 之间',
                    'data': None
                }, status=status.HTTP_400_BAD_REQUEST)

            # 判断源节点和目标节点的类型
            source_type = self._determine_node_type(source_name)
            target_type = self._determine_node_type(target_name)

            if source_type == 'other' and target_type == 'other':
                # 可能节点根本不存在于数据库中
                source_exists = CERNAxis.objects.filter(
                    Q(mirna=source_name) | Q(cerna=source_name)
                ).exists()
                target_exists = CERNAxis.objects.filter(
                    Q(mirna=target_name) | Q(cerna=target_name)
                ).exists()
                if not source_exists or not target_exists:
                    return Response({
                        'code': 404,
                        'message': f'节点不存在: {source_name if not source_exists else target_name}',
                        'data': {'nodes': [], 'edges': [], 'paths': []}
                    }, status=status.HTTP_200_OK)

            # 构建邻接表: {node_id: {neighbor_id: [edge_data_list]}}
            # BFS 逐层扩展
            graph = {}
            node_types = {}  # node_id -> type
            all_edges = {}   # (mirna, cerna) -> edge_data

            # 初始化
            node_types[source_name] = source_type
            node_types[target_name] = target_type

            frontier = {source_name}
            visited = {source_name}

            MAX_EDGES_PER_HOP = 5000       # 单层最大边数
            MAX_FRONTIER_SIZE = 3000       # 单层最大前沿节点数

            for hop in range(max_hop):
                if not frontier:
                    break

                # 限制前沿大小，防止枢纽节点导致查询爆炸
                if len(frontier) > MAX_FRONTIER_SIZE:
                    frontier = set(list(frontier)[:MAX_FRONTIER_SIZE])

                frontier_list = list(frontier)
                t0 = time.time()

                # 关键优化：将 OR 查询拆分为两个独立查询，每个都能命中单列索引
                # Q(mirna__in=X) | Q(cerna__in=X) 会强制 PostgreSQL 全表扫描
                # 拆开后各走各的索引，再在 Python 中合并去重
                mirna_edges = list(CERNAxis.objects.filter(
                    mirna__in=frontier_list
                ).values(
                    'mirna', 'cerna', 'cerna_type', 'species',
                    'database', 'binding_score', 'regulate_type'
                )[:MAX_EDGES_PER_HOP])

                cerna_edges = list(CERNAxis.objects.filter(
                    cerna__in=frontier_list
                ).values(
                    'mirna', 'cerna', 'cerna_type', 'species',
                    'database', 'binding_score', 'regulate_type'
                )[:MAX_EDGES_PER_HOP])

                # 合并去重（以 (mirna, cerna) 为 key）
                seen_keys = set()
                combined_edges = []
                for edge in mirna_edges:
                    key = (edge['mirna'], edge['cerna'])
                    if key not in seen_keys:
                        seen_keys.add(key)
                        combined_edges.append(edge)
                for edge in cerna_edges:
                    key = (edge['mirna'], edge['cerna'])
                    if key not in seen_keys:
                        seen_keys.add(key)
                        combined_edges.append(edge)

                logger.info(
                    f'[PathSearch] hop={hop+1} frontier={len(frontier)} '
                    f'mirna_edges={len(mirna_edges)} cerna_edges={len(cerna_edges)} '
                    f'combined={len(combined_edges)} time={time.time()-t0:.2f}s'
                )

                next_frontier = set()

                for edge in combined_edges:
                    mirna = edge['mirna']
                    cerna = edge['cerna']
                    cerna_type = edge['cerna_type']

                    # 记录节点类型
                    if mirna not in node_types:
                        node_types[mirna] = 'miRNA'
                    if cerna not in node_types:
                        node_types[cerna] = self._map_cerna_type(cerna_type)

                    # 记录边（以 mirna 为 source, cerna 为 target）
                    edge_key = (mirna, cerna)
                    if edge_key not in all_edges:
                        all_edges[edge_key] = {
                            'source': mirna,
                            'target': cerna,
                            'species': edge['species'] or '',
                            'database': edge['database'] or '',
                            'cerna_type': cerna_type or '',
                            'regulate_type': edge['regulate_type'] or 'unknown',
                            'binding_score': float(edge['binding_score']) if edge['binding_score'] is not None else None
                        }

                    # 更新图结构（无向图）
                    if mirna not in graph:
                        graph[mirna] = {}
                    if cerna not in graph[mirna]:
                        graph[mirna][cerna] = []
                    graph[mirna][cerna].append(edge_key)

                    if cerna not in graph:
                        graph[cerna] = {}
                    if mirna not in graph[cerna]:
                        graph[cerna][mirna] = []
                    graph[cerna][mirna].append(edge_key)

                    # 扩展前沿
                    if mirna in frontier and cerna not in visited:
                        next_frontier.add(cerna)
                        visited.add(cerna)
                    elif cerna in frontier and mirna not in visited:
                        next_frontier.add(mirna)
                        visited.add(mirna)

                frontier = next_frontier

            # 检查目标节点是否在图中（是否可达）
            if target_name not in graph:
                return Response({
                    'code': 200,
                    'message': f'在 {max_hop} 跳内未找到从 {source_name} 到 {target_name} 的通路',
                    'data': {
                        'source_type': source_type,
                        'target_type': target_type,
                        'nodes': [
                            {'id': source_name, 'type': source_type, 'name': source_name},
                            {'id': target_name, 'type': target_type, 'name': target_name}
                        ],
                        'edges': [],
                        'paths': [],
                        'statistics': {
                            'total_paths': 0,
                            'hop_count': 0,
                            'node_count': 2,
                            'edge_count': 0
                        }
                    }
                }, status=status.HTTP_200_OK)

            # BFS 查找所有通路
            all_paths = []
            # 队列: (current_node, path_nodes, path_edges)
            queue = [(source_name, [source_name], [])]

            for hop in range(max_hop):
                next_queue = []
                for current, path_nodes, path_edges in queue:
                    neighbors = graph.get(current, {})
                    for neighbor, edge_keys in neighbors.items():
                        if neighbor in path_nodes:
                            continue  # 避免环路
                        for ek in edge_keys:
                            new_path_nodes = path_nodes + [neighbor]
                            new_path_edges = path_edges + [ek]
                            if neighbor == target_name:
                                all_paths.append({
                                    'nodes': new_path_nodes,
                                    'edges': new_path_edges,
                                    'length': len(new_path_edges)
                                })
                            next_queue.append((neighbor, new_path_nodes, new_path_edges))
                queue = next_queue

                # 限制通路数量，防止爆炸
                if len(all_paths) >= 200:
                    break

            # 去重通路（按 edges 集合去重）
            unique_paths = []
            seen_edge_sets = set()
            for p in all_paths:
                edge_set = frozenset(p['edges'])
                if edge_set not in seen_edge_sets:
                    seen_edge_sets.add(edge_set)
                    unique_paths.append(p)
            all_paths = unique_paths[:100]  # 最多返回 100 条通路

            # 收集所有通路中涉及的节点和边
            path_node_ids = set()
            path_edge_keys = set()
            for p in all_paths:
                for n in p['nodes']:
                    path_node_ids.add(n)
                for e in p['edges']:
                    path_edge_keys.add(e)

            # 如果没有通路，也返回空
            if not all_paths:
                return Response({
                    'code': 200,
                    'message': f'在 {max_hop} 跳内未找到从 {source_name} 到 {target_name} 的通路',
                    'data': {
                        'source_type': source_type,
                        'target_type': target_type,
                        'nodes': [
                            {'id': source_name, 'type': source_type, 'name': source_name},
                            {'id': target_name, 'type': target_type, 'name': target_type}
                        ],
                        'edges': [],
                        'paths': [],
                        'statistics': {
                            'total_paths': 0,
                            'hop_count': 0,
                            'node_count': 2,
                            'edge_count': 0
                        }
                    }
                }, status=status.HTTP_200_OK)

            # 构建 Cytoscape 节点列表
            nodes = []
            for nid in path_node_ids:
                nodes.append({
                    'id': nid,
                    'type': node_types.get(nid, 'other'),
                    'name': nid
                })

            # 构建 Cytoscape 边列表
            edges = []
            for ek in path_edge_keys:
                edge_data = all_edges[ek]
                edges.append({
                    'id': f"{edge_data['source']}_{edge_data['target']}",
                    'source': edge_data['source'],
                    'target': edge_data['target'],
                    'species': edge_data['species'],
                    'database': edge_data['database'],
                    'cerna_type': edge_data['cerna_type'],
                    'regulate_type': edge_data['regulate_type'],
                    'binding_score': edge_data['binding_score']
                })

            # 为每条通路分配颜色（用于前端高亮）
            path_colors = [
                '#ef4444', '#3b82f6', '#10b981', '#f59e0b', '#8b5cf6',
                '#ec4899', '#06b6d4', '#f97316', '#6366f1', '#84cc16'
            ]
            formatted_paths = []
            for i, p in enumerate(all_paths):
                formatted_paths.append({
                    'id': f'path_{i}',
                    'nodes': p['nodes'],
                    'edges': [f"{all_edges[e]['source']}_{all_edges[e]['target']}" for e in p['edges']],
                    'length': p['length'],
                    'color': path_colors[i % len(path_colors)]
                })

            return Response({
                'code': 200,
                'message': f'找到 {len(all_paths)} 条通路',
                'data': {
                    'source_type': source_type,
                    'target_type': target_type,
                    'nodes': nodes,
                    'edges': edges,
                    'paths': formatted_paths,
                    'statistics': {
                        'total_paths': len(all_paths),
                        'max_hop': max_hop,
                        'node_count': len(nodes),
                        'edge_count': len(edges)
                    }
                }
            }, status=status.HTTP_200_OK)

        except ValueError as e:
            return Response({
                'code': 400,
                'message': f'参数错误: {str(e)}',
                'data': None
            }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f'通路搜索失败: {str(e)}')
            return Response({
                'code': 500,
                'message': f'服务器错误: {str(e)}',
                'data': None
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# 接口3：展开次级节点邻边接口
class ExpandNodeView(APIView):
    """
    展开次级节点邻边接口
    功能：根据指定节点ID，查询其未展示的邻边/节点（排除已渲染的节点）
    优化：仅返回新增的nodes和edges
    """

    def get(self, request):
        try:
            # 获取请求参数
            expand_node = request.query_params.get('expand_node', '').strip()
            existing_nodes_param = request.query_params.get('existing_nodes', '[]')
            species = request.query_params.get('species', '').strip()
            database = request.query_params.get('database', '').strip()
            cerna_type = request.query_params.get('type', '').strip()

            # 参数校验
            if not expand_node:
                return Response({
                    'code': 400,
                    'data': {'nodes': [], 'edges': []},
                    'msg': '要展开的节点ID不能为空'
                }, status=status.HTTP_400_BAD_REQUEST)

            # 解析已存在的节点列表
            import json
            try:
                existing_nodes = json.loads(existing_nodes_param)
                if not isinstance(existing_nodes, list):
                    existing_nodes = []
            except:
                existing_nodes = []

            # 构建查询：查找包含展开节点的所有关系
            from django.db.models import Q
            queryset = CERNAxis.objects.filter(
                Q(mirna=expand_node) | Q(cerna=expand_node)
            )

            # 应用筛选条件
            if species:
                queryset = queryset.filter(species=species)
            if database:
                queryset = queryset.filter(database__icontains=database)
            if cerna_type:
                queryset = queryset.filter(cerna_type=cerna_type)

            # 限制返回边数≤200条
            queryset = queryset[:200]

            # 提取新增节点和边（排除已存在的节点）
            nodes = []
            edges = []
            node_ids = set(existing_nodes)  # 已存在的节点ID集合

            for record in queryset:
                # 确定展开节点的邻居
                if record.mirna == expand_node:
                    neighbor_id = record.cerna
                    neighbor_type = record.cerna_type
                    source = expand_node
                    target = neighbor_id
                else:  # record.cerna == expand_node
                    neighbor_id = record.mirna
                    neighbor_type = 'miRNA'
                    source = neighbor_id
                    target = expand_node

                # 检查邻居是否已存在
                neighbor_exists = neighbor_id in node_ids

                # 添加新增节点
                if not neighbor_exists and neighbor_id not in node_ids:
                    nodes.append({
                        'id': neighbor_id,
                        'type': neighbor_type,
                        'name': neighbor_id
                    })
                    node_ids.add(neighbor_id)

                # 添加边（总是添加，因为边可能未被渲染）
                edges.append({
                    'source': source,
                    'target': target,
                    'species': record.species,
                    'database': record.database,
                    'type': record.cerna_type,
                    'regulate_type': record.regulate_type,
                    'binding_score': record.binding_score
                })

            return Response({
                'code': 200,
                'data': {
                    'nodes': nodes,
                    'edges': edges
                },
                'msg': 'success'
            }, status=status.HTTP_200_OK)

        except Exception as e:
            logger.error(f'展开节点失败: {str(e)}')
            return Response({
                'code': 500,
                'data': {'nodes': [], 'edges': []},
                'msg': f'服务器错误: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)