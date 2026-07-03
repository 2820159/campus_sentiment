import os

# 获取数据库URI
def get_database_uri():
    """根据环境变量获取数据库连接URI"""
    db_type = os.environ.get('DB_TYPE', 'sqlite')
    
    if db_type == 'mysql':
        host = os.environ.get('DB_HOST', 'localhost')
        port = os.environ.get('DB_PORT', '3306')
        user = os.environ.get('DB_USER', 'root')
        password = os.environ.get('DB_PASSWORD', '123456')
        db_name = os.environ.get('DB_NAME', 'campus_sentiment')
        return f'mysql+pymysql://{user}:{password}@{host}:{port}/{db_name}?charset=utf8mb4'
    else:
        # SQLite数据库文件
        db_dir = os.path.join(os.path.dirname(__file__), 'instance')
        os.makedirs(db_dir, exist_ok=True)
        db_path = os.path.join(db_dir, 'campus_sentiment.db')
        return f'sqlite:///{db_path}'


class Config:
    # Flask密钥
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'campus-sentiment-secret-key-2026'
    
    # 数据库配置
    SQLALCHEMY_DATABASE_URI = get_database_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False
    
    # 分页配置
    POSTS_PER_PAGE = 15
    
    # 上传配置
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'static', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB


class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_ECHO = True


class ProductionConfig(Config):
    DEBUG = False


config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
