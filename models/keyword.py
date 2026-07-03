from datetime import datetime
from models import db


class Keyword(db.Model):
    __tablename__ = 'keywords'

    id = db.Column(db.Integer, primary_key=True)
    keyword = db.Column(db.String(128), unique=True, nullable=False)
    category = db.Column(db.String(64), nullable=False)
    level = db.Column(db.Enum('danger', 'warning', 'notice'), default='notice', nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    hit_count = db.Column(db.Integer, default=0, nullable=False)
    created_by = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)

    LEVEL_MAP = {
        'danger': ('高危', 'danger'),
        'warning': ('警告', 'warning'),
        'notice': ('提示', 'info'),
    }

    CATEGORY_LIST = ['校园安全', '教学管理', '学生生活', '其他']

    def get_level_label(self):
        return self.LEVEL_MAP.get(self.level, ('未知', 'secondary'))[0]

    def get_level_class(self):
        return self.LEVEL_MAP.get(self.level, ('未知', 'secondary'))[1]

    def __repr__(self):
        return f'<Keyword {self.keyword}>'


class Alert(db.Model):
    __tablename__ = 'alerts'

    id = db.Column(db.Integer, primary_key=True)
    keyword_id = db.Column(db.Integer, nullable=False)
    post_id = db.Column(db.Integer, nullable=False)
    keyword = db.Column(db.String(128), nullable=False)
    level = db.Column(db.Enum('danger', 'warning', 'notice'), nullable=False)
    alert_time = db.Column(db.DateTime, default=datetime.now, nullable=False)
    status = db.Column(db.Enum('pending', 'handling', 'resolved'), default='pending', nullable=False)
    handler_id = db.Column(db.Integer)
    handle_note = db.Column(db.Text)
    handle_time = db.Column(db.DateTime)

    LEVEL_MAP = {
        'danger': ('高危', 'danger'),
        'warning': ('警告', 'warning'),
        'notice': ('提示', 'info'),
    }

    STATUS_MAP = {
        'pending': ('待处理', 'warning'),
        'handling': ('处理中', 'primary'),
        'resolved': ('已解决', 'success'),
    }

    def get_level_label(self):
        return self.LEVEL_MAP.get(self.level, ('未知', 'secondary'))[0]

    def get_level_class(self):
        return self.LEVEL_MAP.get(self.level, ('未知', 'secondary'))[1]

    def get_status_label(self):
        return self.STATUS_MAP.get(self.status, ('未知', 'secondary'))[0]

    def get_status_class(self):
        return self.STATUS_MAP.get(self.status, ('未知', 'secondary'))[1]

    def to_dict(self):
        return {
            'id': self.id,
            'keyword': self.keyword,
            'post_id': self.post_id,
            'level': self.level,
            'level_label': self.get_level_label(),
            'alert_time': self.alert_time.strftime('%Y-%m-%d %H:%M:%S') if self.alert_time else '',
            'status': self.status,
            'status_label': self.get_status_label(),
        }

    def __repr__(self):
        return f'<Alert {self.id}: {self.keyword}>'
