# ceRNAxis 数据库后端API

基于Django REST Framework的ceRNAxis数据库后端API，支持数据库记录的检索、筛选、分页和导出功能。

## 项目结构

```
ceRNAxis_backend/
├── cerna_project/                 # Django项目主目录
│   ├── cerna_app/                 # 应用目录
│   │   ├── migrations/            # 数据库迁移
│   │   ├── __init__.py
│   │   ├── admin.py               # 后台管理
│   │   ├── apps.py
│   │   ├── models.py              # 数据模型
│   │   ├── serializers.py         # 序列化器
│   │   ├── urls.py                # 应用路由
│   │   ├── views.py               # API视图
│   │   └── tests.py
│   ├── cerna_project/             # 项目配置
│   │   ├── __init__.py
│   │   ├── settings.py            # 项目设置
│   │   ├── urls.py                # 主路由
│   │   └── wsgi.py
│   ├── .env.example               # 环境变量示例
│   ├── db.sqlite3                 # SQLite数据库文件
│   ├── init_data.py               # 初始化测试数据
│   ├── create_test_data.py        # 创建测试数据
│   ├── import_large_csv.py        # 导入大型CSV文件
│   ├── test_api.py                # API测试脚本
│   ├── test_visualization_api.py  # 可视化API测试脚本
│   ├── manage.py                  # Django管理脚本
│   └── requirements.txt           # Python依赖包
├── scripts/                       # 脚本文件目录
│   ├── create_test_csv.py         # 创建测试CSV数据
│   ├── simple_test.py             # 简单数据库测试
│   └── test_import.py             # 测试导入功能
├── docs/                          # 文档目录
│   ├── API接口规范文档/
│   ├── 数据库文档/
│   ├── 开发规范文档/
│   ├── 部署指南/
│   └── README.md文档
├── data/                          # 数据文件目录
│   └── test_cerna_data.csv        # 测试数据文件
├── venv/                          # Python虚拟环境
├── requirements.txt               # 项目依赖包列表（根目录）
└── README.md                      # 本文件
```

## 环境要求

- Python 3.8+
- PostgreSQL 12+（或使用SQLite作为开发环境）
- Django 5.0+
- Django REST Framework

## 快速开始

### 1. 环境设置

```bash
# 克隆项目
cd e:\毕设\ceRNAxis_backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境（Windows）
venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 数据库设置

项目默认配置为PostgreSQL，如需使用SQLite可修改`cerna_project/cerna_project/settings.py`中的数据库配置。

#### PostgreSQL配置
1. 创建PostgreSQL数据库
```sql
CREATE DATABASE cerna_db;
```

2. 修改环境变量（复制.env.example为.env并修改）
```
DB_NAME=cerna_db
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
```

#### SQLite配置（开发备用）
在`settings.py`中注释PostgreSQL配置，取消注释SQLite配置。

### 3. 数据库迁移

```bash
cd cerna_project
python manage.py makemigrations
python manage.py migrate
```

### 4. 创建管理员用户

```bash
python manage.py createsuperuser
```

### 5. 添加测试数据

```bash
python init_data.py
```

### 6. 启动开发服务器

```bash
python manage.py runserver
```

服务将在 http://localhost:8000 启动。

## API端点

所有API端点都以 `/api/cerna/` 为前缀。

### 1. 获取数据库记录
**GET** `/api/cerna/database/records`

支持搜索、筛选、分页功能。

**请求参数：**
- `page`: 页码，默认1
- `pageSize`: 每页记录数，默认10
- `search`: 搜索关键词（在gene_symbol, gene_name, species, tissue字段中搜索）
- `species`: 物种筛选（精确匹配）
- `tissue`: 组织筛选（精确匹配）
- `databaseSource`: 数据库来源筛选（精确匹配）
- `minExpression`: 最小表达水平（范围筛选）
- `maxExpression`: 最大表达水平（范围筛选）

**示例请求：**
```
GET /api/cerna/database/records?page=1&pageSize=10&search=GENE001&species=Human&minExpression=20&maxExpression=80
```

**响应格式：**
```json
{
  "success": true,
  "message": "Success",
  "data": {
    "data": [
      {
        "id": 1,
        "geneSymbol": "GENE001",
        "geneName": "Gene Name 1",
        "species": "Human",
        "tissue": "Liver",
        "expressionLevel": 45.67,
        "interactionCount": 23,
        "databaseSource": "NCBI",
        "publicationCount": 12,
        "lastUpdated": "2024-03-01",
        "createdAt": "2024-03-04T10:30:00Z"
      }
    ],
    "total": 1500,
    "page": 1,
    "pageSize": 10
  }
}
```

### 2. 获取数据库统计信息
**GET** `/api/cerna/database/statistics`

**响应格式：**
```json
{
  "success": true,
  "message": "Success",
  "data": {
    "totalRecords": 1500,
    "lastUpdated": "2024-03-01"
  }
}
```

### 3. 获取筛选器选项
**GET** `/api/cerna/database/filter-options`

**响应格式：**
```json
{
  "success": true,
  "message": "Success",
  "data": {
    "species": ["Human", "Mouse", "Rat"],
    "tissues": ["Liver", "Brain", "Heart", "Kidney", "Lung"],
    "databaseSources": ["NCBI", "Ensembl", "UCSC"]
  }
}
```

### 4. 导出数据
**GET** `/api/cerna/database/export`

支持CSV、JSON、TSV格式导出。

**请求参数：**
- `format`: 导出格式（csv、json、tsv），默认csv
- `search`: 搜索关键词
- `species`: 物种筛选
- `tissue`: 组织筛选
- `databaseSource`: 数据库来源筛选
- `minExpression`: 最小表达水平
- `maxExpression`: 最大表达水平

**示例请求：**
```
GET /api/cerna/database/export?format=csv&species=Human&tissue=Liver
```

### 5. ceRNA查询接口（原有功能）
**POST** `/api/cerna/query/`

用于查询ceRNA调控轴和表达量数据，支持可视化展示。

## 数据模型

### DatabaseRecord表结构
| 字段名 | 类型 | 描述 |
|--------|------|------|
| id | Integer | 主键 |
| gene_symbol | Char(50) | 基因符号 |
| gene_name | Char(200) | 基因名称 |
| species | Char(50) | 物种 |
| tissue | Char(100) | 组织 |
| expression_level | Decimal(10,2) | 表达水平 |
| interaction_count | Integer | ceRNA交互数量 |
| database_source | Char(50) | 数据库来源 |
| publication_count | Integer | 相关文献数量 |
| last_updated | Date | 最后更新日期 |
| created_at | DateTime | 创建时间 |

### 索引
- gene_symbol
- species
- tissue
- database_source

## 前端对接

前端已实现数据转换层，可适应不同后端数据结构。转换函数如下：

```javascript
const transformDatabaseRecord = (record) => {
  return {
    id: record.id || record._id || record.gene_id,
    geneSymbol: record.geneSymbol || record.gene_symbol || record.symbol,
    geneName: record.geneName || record.gene_name || record.name,
    species: record.species || record.organism,
    tissue: record.tissue || record.tissue_type,
    expressionLevel: record.expressionLevel || record.expression_level || record.expr,
    interactionCount: record.interactionCount || record.interaction_count || record.num_interactions,
    databaseSource: record.databaseSource || record.database_source || record.source,
    publicationCount: record.publicationCount || record.publication_count || record.num_publications,
    lastUpdated: record.lastUpdated || record.last_updated || record.updated_at,
  }
}
```

## 错误处理

所有API返回统一的错误格式：

```json
{
  "success": false,
  "message": "错误描述",
  "data": null
}
```

**HTTP状态码：**
- 200: 成功
- 400: 请求参数错误
- 404: 资源不存在
- 500: 服务器内部错误

## 开发指南

### 添加新字段
1. 修改 `cerna_app/models.py` 中的 DatabaseRecord 模型
2. 创建迁移文件：`python manage.py makemigrations`
3. 应用迁移：`python manage.py migrate`
4. 更新 `cerna_app/serializers.py` 中的 DatabaseRecordSerializer
5. 更新API文档

### 扩展筛选功能
1. 在 `cerna_app/views.py` 中的 DatabaseRecordsView 和 DatabaseExportView 中添加新的筛选条件
2. 更新API文档

## 部署建议

### 生产环境配置
1. 将 `DEBUG` 设置为 `False`
2. 配置 `ALLOWED_HOSTS`
3. 使用环境变量管理敏感信息
4. 配置数据库连接池
5. 启用HTTPS

### 性能优化
1. 数据库查询添加适当索引
2. 使用缓存（Redis/Memcached）
3. 分页查询优化
4. 导出功能支持异步处理

## 许可证

MIT License