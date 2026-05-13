import os
from pathlib import Path

# 基础路径
BASE_DIR = Path(__file__).resolve().parent.parent

# 安全密钥（开发环境可直接用，生产环境需替换）
SECRET_KEY = 'django-insecure-xxx-your-secret-key-xxx'

# 调试模式（开发时开启，生产关闭）
DEBUG = True

# 允许的主机（开发环境允许所有）
ALLOWED_HOSTS = ['*']

# 应用注册（添加自定义app和第三方库）
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # 第三方库
    'rest_framework',
    'corsheaders',
    # 自定义应用
    'cerna_app',
]

# 中间件（添加跨域中间件，必须放在CommonMiddleware前）
MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',  # 跨域核心
    'django.middleware.common.CommonMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# 跨域配置（允许前端3000端口访问）
CORS_ALLOW_ALL_ORIGINS = True  # 开发环境简化配置
# 生产环境推荐精准配置：
# CORS_ALLOWED_ORIGINS = [
#     "http://localhost:3000",
#     "http://127.0.0.1:3000",
# ]

ROOT_URLCONF = 'cerna_project.urls'

# 模板配置（无需修改）
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'cerna_project.wsgi.application'

# 数据库配置（默认SQLite，也可改为MySQL）
#DATABASES = {
    # === 方案1：默认SQLite（无需额外配置，推荐毕设使用） ===
    #'default': {
    #    'ENGINE': 'django.db.backends.sqlite3',
    #    'NAME': BASE_DIR / 'db.sqlite3',
    #}
    # === 方案2：MySQL配置（需先创建数据库） ===
    # 'default': {
    #     'ENGINE': 'django.db.backends.mysql',
    #     'NAME': 'cerna_db',  # 数据库名
    #     'USER': 'root',      # 用户名
    #     'PASSWORD': '123456',# 密码
    #     'HOST': 'localhost', # 地址
    #     'PORT': '3306',      # 端口
    #     'OPTIONS': {
    #         'charset': 'utf8mb4'
    #     }
    # }
#}

DATABASES = {
    'default': {
        # 改为PostgreSQL引擎
        'ENGINE': 'django.db.backends.postgresql',
        # 数据库名（步骤2创建的cerna_db）
        'NAME': 'cerna_db',
        # PostgreSQL默认用户名（安装时创建的）
        'USER': 'postgres',
        # 安装时设置的postgres密码（如123456）
        'PASSWORD': '123456',
        # 本地数据库地址
        'HOST': 'localhost',
        # PostgreSQL默认端口
        'PORT': '5432',
    }
}

# 密码验证（无需修改）
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# 国际化（简化配置）
LANGUAGE_CODE = 'zh-hans'
TIME_ZONE = 'Asia/Shanghai'
USE_I18N = True
USE_TZ = True

# 静态文件（无需修改）
STATIC_URL = 'static/'

# 默认主键字段类型
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# 自动斜杠追加设置
APPEND_SLASH = True