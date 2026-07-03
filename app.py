# -*- coding: utf-8 -*-
"""
校园网络舆情监测与分析平台 - Flask应用工厂
"""
import os
from flask import Flask
from config import config
from models import db, login_manager


def create_app(config_name=None):
    """创建Flask应用"""
    if config_name is None:
        config_name = os.environ.get('FLASK_CONFIG', 'default')

    app = Flask(__name__)
    app.config.from_object(config.get(config_name))

    # 初始化扩展
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = '请先登录'
    login_manager.login_message_category = 'warning'

    # 注册蓝图
    from routes.auth import auth_bp
    from routes.dashboard import dashboard_bp
    from routes.posts import posts_bp
    from routes.analysis import analysis_bp
    from routes.alerts import alerts_bp
    from routes.keywords import keywords_bp
    from routes.reports import reports_bp
    from routes.crawl import crawl_bp

    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(dashboard_bp, url_prefix='/dashboard')
    app.register_blueprint(posts_bp, url_prefix='/posts')
    app.register_blueprint(analysis_bp, url_prefix='/analysis')
    app.register_blueprint(alerts_bp, url_prefix='/alerts')
    app.register_blueprint(keywords_bp, url_prefix='/keywords')
    app.register_blueprint(reports_bp, url_prefix='/reports')
    app.register_blueprint(crawl_bp, url_prefix='/crawl')

    # 根路由重定向到仪表盘
    @app.route('/')
    def index():
        from flask import redirect, url_for
        return redirect(url_for('dashboard.index'))

    # 模板上下文处理器
    @app.context_processor
    def inject_globals():
        from datetime import datetime
        from models.keyword import Alert, Keyword
        pending_alerts_count = 0
        try:
            pending_alerts_count = Alert.query.filter_by(status='pending').count()
        except Exception:
            pass
        return {
            'now': datetime.now,
            'pending_alerts_count': pending_alerts_count,
            'Keyword': Keyword,
        }

    # 错误处理
    @app.errorhandler(404)
    def not_found(e):
        from flask import render_template
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def internal_error(e):
        from flask import render_template
        return render_template('errors/500.html'), 500

    # 创建数据库表
    with app.app_context():
        db.create_all()
        # 初始化默认数据
        _init_default_data()

    return app


def _init_default_data():
    """初始化默认数据（创建数据库表后执行）"""
    from models.user import User
    from models.keyword import Keyword

    # 检查是否已有用户，避免重复初始化
    if User.query.first() is not None:
        return

    # 创建默认管理员 (密码: admin123)
    admin = User(
        username='admin',
        email='admin@campus.edu.cn',
        real_name='系统管理员',
        role='admin',
        is_active=True
    )
    admin.set_password('admin123')
    db.session.add(admin)

    # 创建默认分析师 (密码: analyst123)
    analyst = User(
        username='analyst',
        email='analyst@campus.edu.cn',
        real_name='舆情分析员',
        role='analyst',
        is_active=True
    )
    analyst.set_password('analyst123')
    db.session.add(analyst)

    # 创建默认查看者 (密码: viewer123)
    viewer = User(
        username='viewer',
        email='viewer@campus.edu.cn',
        real_name='普通查看员',
        role='viewer',
        is_active=True
    )
    viewer.set_password('viewer123')
    db.session.add(viewer)

    # 预设关键词
    default_keywords = [
        ('打架', '校园安全', 'danger'),
        ('斗殴', '校园安全', 'danger'),
        ('火灾', '校园安全', 'danger'),
        ('盗窃', '校园安全', 'warning'),
        ('骚扰', '校园安全', 'warning'),
        ('挂科', '教学管理', 'warning'),
        ('抄袭', '教学管理', 'warning'),
        ('食堂', '学生生活', 'notice'),
        ('宿舍', '学生生活', 'notice'),
        ('投诉', '学生生活', 'warning'),
        ('停水', '学生生活', 'warning'),
        ('停电', '学生生活', 'warning'),
        ('奖学金', '教学管理', 'notice'),
        ('心理', '学生生活', 'warning'),
        ('抑郁', '学生生活', 'danger'),
        ('欺凌', '校园安全', 'danger'),
        ('网贷', '学生生活', 'danger'),
    ]
    for kw, cat, lvl in default_keywords:
        keyword = Keyword(keyword=kw, category=cat, level=lvl, created_by=admin.id)
        db.session.add(keyword)

    db.session.commit()
    print('[OK] 初始化完成：已创建默认用户和关键词')
    print('  管理员账号: admin / admin123')
    print('  分析员账号: analyst / analyst123')
    print('  查看者账号: viewer / viewer123')
