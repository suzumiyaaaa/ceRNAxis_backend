from django.urls import path
from .views import (
    CERNAQueryView,
    CERNAxisImportView,
    CERNAxisQueryView,
    DatabaseRecordsView,
    DatabaseStatisticsView,
    DatabaseFilterOptionsView,
    DatabaseExportView,
    NetworkTopologyView,
    CorrelationNetworkView,
    ExpressionHeatmapView,
    NodeSearchView,
    FirstDegreeNeighborsView,
    ExpandNodeView,
    PathSearchView
)

urlpatterns = [
    # ceRNA查询接口
    path('query/', CERNAQueryView.as_view(), name='cerna_query'),

    # ceRNA互作数据API接口（符合开发规范要求）
    path('cerna/import/', CERNAxisImportView.as_view(), name='cerna_import'),
    path('cerna/query/', CERNAxisQueryView.as_view(), name='cerna_axis_query'),

    # ceRNAxis数据库API接口
    path('database/records/', DatabaseRecordsView.as_view(), name='database_records'),
    path('database/statistics/', DatabaseStatisticsView.as_view(), name='database_statistics'),
    path('database/filter-options/', DatabaseFilterOptionsView.as_view(), name='database_filter_options'),
    path('database/export/', DatabaseExportView.as_view(), name='database_export'),

    # 可视化模块API接口（适配前端）
    path('network/topology/', NetworkTopologyView.as_view(), name='network_topology'),
    path('network/correlation/', CorrelationNetworkView.as_view(), name='network_correlation'),
    path('expression/heatmap/', ExpressionHeatmapView.as_view(), name='expression_heatmap'),

    # 可视化图开发规范接口
    path('visualization/node-search/', NodeSearchView.as_view(), name='node_search'),
    path('visualization/first-degree-neighbors/', FirstDegreeNeighborsView.as_view(), name='first_degree_neighbors'),
    path('visualization/expand-node/', ExpandNodeView.as_view(), name='expand_node'),

    # ceRNA 多级通路搜索接口
    path('path-search/', PathSearchView.as_view(), name='path_search'),
]