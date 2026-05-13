# ceRNAxis 后端项目

百万级ceRNA互作数据的数据库导入与查询后端系统。

## 项目结构

```
cerna_project/
├── manage.py                 # Django项目管理脚本
├── db.sqlite3               # SQLite数据库文件（开发环境）
├── .env.example             # 环境变量配置文件示例
├── README.md               # 本文件
├── cerna_app/              # Django应用目录
│   ├── models.py           # 数据模型定义
│   ├── views.py            # API视图函数
│   ├── urls.py             # URL路由配置
│   ├── serializers.py      # 序列化器
│   └── ...
├── cerna_project/          # Django项目配置目录
│   ├── settings.py         # 项目设置
│   ├── urls.py             # 主URL配置
│   └── ...
├── scripts/                # 数据导入和工具脚本
│   ├── import_full_final.py      # 完整数据导入脚本
│   ├── import_real_data_v2.py    # 增强版数据导入
│   ├── check_*.py                # 数据检查脚本
│   └── ...
├── tests/                  # API测试脚本
│   ├── test_api.py               # 基础API测试
│   ├── test_cerna_new_apis.py    # ceRNA API测试
│   └── ...
├── docs/                   # 项目文档
│   └── API_README.md      # 详细API文档
├── logs/                  # 日志文件目录
│   └── import.log        # 数据导入日志
└── backups/              # 备份文件目录
```

## 快速开始

### 1. 环境设置
```bash
# 激活虚拟环境（Windows）
venv\Scripts\activate

# 安装依赖（如果requirements.txt存在）
pip install -r requirements.txt
```

### 2. 数据库迁移
```bash
python manage.py makemigrations
python manage.py migrate
```

### 3. 启动开发服务器
```bash
python manage.py runserver 0.0.0.0:8000
```

### 4. 数据导入（使用脚本）
```bash
# 导入完整数据（推荐）
python scripts/import_full_final.py

# 或使用增强版导入
python scripts/import_real_data_v2.py
```

## API接口

### ceRNA互作数据API（符合开发规范）
- **数据导入**: `POST /api/cerna/cerna/import/`
- **数据查询**: `GET /api/cerna/cerna/query/`

### 详细API文档
请查看 [docs/API_README.md](docs/API_README.md) 获取完整的API使用说明。

## 开发规范实现

✅ **已完成的后端接口层功能**：

1. **数据导入接口**
   - 支持CSV文件上传
   - 批量入库（每批3000条）
   - 字段验证和长度检查

2. **数据查询接口**
   - 分页查询（page + pageSize）
   - 多条件筛选（8个筛选字段）
   - 全字段关键词检索
   - 组合查询支持

3. **性能优化**
   - 数据库索引设计
   - 分页查询优化
   - 批量导入内存控制

## 测试

运行所有API测试：
```bash
python tests/test_cerna_new_apis.py
```

## 部署说明

### 生产环境配置
1. 复制 `.env.example` 为 `.env` 并配置环境变量
2. 修改 `settings.py` 中的数据库配置（推荐使用PostgreSQL）
3. 设置 `DEBUG = False`
4. 配置CORS白名单

### 数据库配置（PostgreSQL）
在 `cerna_project/settings.py` 中配置：
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'cerna_db',
        'USER': 'postgres',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

## 项目状态

- ✅ 数据库层开发完成
- ✅ 后端接口层开发完成
- ⏳ 前端页面层开发（待进行）

## 联系方式

项目开发团队 - ceRNAxis后端开发组

---
**最后更新**: 2026-03-17
**版本**: v1.0