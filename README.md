# 校园网络舆情监测与分析平台

基于 Flask 开发的校园网络舆情监测与分析系统，支持舆情数据采集、情感分析、主题分类、关键词监控、预警管理和报告生成等完整功能。

## 功能模块

| 模块 | 功能 |
|------|------|
| 📊 **仪表盘** | 核心指标总览、情感分布、主题分布、趋势图、来源分布 |
| 📰 **舆情数据** | 帖子浏览、筛选（情感/来源/主题/关键词）、详情查看、标记处理 |
| 📈 **数据分析** | 情感分析、主题分析、趋势分析（支持7/14/30/90天） |
| ⚠️ **预警管理** | 关键词命中自动生成预警，支持处理流程（待处理→处理中→已解决） |
| 🔑 **关键词管理** | 添加/编辑/启用禁用/删除关键词，按类别和级别分组 |
| 📑 **分析报告** | 一键生成日报/周报/月报，含概述、情感分析、主题分布、建议 |
| 🔄 **数据采集** | 手动触发数据采集，自动情感分析和关键词匹配 |
| 👤 **个人中心** | 查看信息、修改密码 |

## 快速启动

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 启动系统

```bash
python run.py
```

### 3. 访问系统

打开浏览器访问：**http://localhost:5000**

## 默认账号

| 角色 | 用户名 | 密码 | 权限 |
|------|--------|------|------|
| 👑 管理员 | `admin` | `admin123` | 全部权限 |
| 🔍 分析员 | `analyst` | `analyst123` | 数据操作、报告生成 |
| 👀 查看者 | `viewer` | `viewer123` | 仅查看 |

## 数据库配置

默认使用 **SQLite**（零配置）。如需切换 MySQL，设置环境变量：

```bash
set DB_TYPE=mysql
set DB_USER=root
set DB_PASSWORD=123456
set DB_NAME=campus_sentiment
```

然后执行 `init_db.sql` 初始化表结构。

## 项目结构

```
campus_sentiment/
├── app.py              # Flask 应用工厂
├── config.py           # 配置管理
├── run.py              # 启动入口
├── init_db.sql         # MySQL 初始化脚本
├── requirements.txt    # Python 依赖
├── models/             # 数据模型
│   ├── user.py         # 用户模型
│   ├── post.py         # 舆情帖子模型
│   ├── keyword.py      # 关键词/预警模型
│   └── report.py       # 报告模型
├── routes/             # 路由模块
│   ├── auth.py         # 登录/登出
│   ├── dashboard.py    # 仪表盘
│   ├── posts.py        # 舆情数据
│   ├── analysis.py     # 数据分析
│   ├── alerts.py       # 预警管理
│   ├── keywords.py     # 关键词管理
│   ├── reports.py      # 报告管理
│   └── crawl.py        # 数据采集
├── services/           # 业务服务
│   ├── sentiment.py    # 情感分析引擎
│   └── crawler.py      # 数据采集器（含模拟数据）
├── templates/          # 页面模板
├── static/             # 静态资源
│   ├── css/style.css
│   └── js/main.js
└── instance/           # SQLite 数据库文件
```

## 技术栈

- **后端**: Flask, Flask-SQLAlchemy, Flask-Login
- **前端**: Bootstrap 5, ECharts, Bootstrap Icons
- **数据库**: SQLite / MySQL
- **数据分析**: jieba（中文分词）

## 开发说明

- 系统默认使用 SQLite，首次启动自动创建数据库和默认用户
- 模拟数据在 `services/crawler.py` 的 `MOCK_DATA` 中，可自行修改扩充
- 情感分析基于规则匹配 + jieba 分词，可替换为深度学习模型
- 接入真实数据源只需修改 `crawl_and_save()` 函数

## 课设信息

网络空间安全专业 课程设计 &copy; 2026