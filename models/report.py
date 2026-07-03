from datetime import datetime
from models import db


class Report(db.Model):
    __tablename__ = 'reports'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(256), nullable=False)
    summary = db.Column(db.Text)
    content = db.Column(db.Text)
    report_type = db.Column(db.Enum('daily', 'weekly', 'monthly', 'event'), default='daily', nullable=False)
    start_date = db.Column(db.Date)
    end_date = db.Column(db.Date)
    total_posts = db.Column(db.Integer, default=0, nullable=False)
    positive_rate = db.Column(db.Float, default=0.0, nullable=False)
    negative_rate = db.Column(db.Float, default=0.0, nullable=False)
    neutral_rate = db.Column(db.Float, default=0.0, nullable=False)
    created_by = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)

    TYPE_MAP = {
        'daily': '日报',
        'weekly': '周报',
        'monthly': '月报',
        'event': '事件报告',
    }

    def get_type_label(self):
        return self.TYPE_MAP.get(self.report_type, '未知')

    def __repr__(self):
        return f'<Report {self.id}: {self.title}>'


class SysLog(db.Model):
    __tablename__ = 'sys_logs'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)
    username = db.Column(db.String(64))
    action = db.Column(db.String(128), nullable=False)
    detail = db.Column(db.Text)
    ip_addr = db.Column(db.String(64))
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)

    def __repr__(self):
        return f'<SysLog {self.id}: {self.action}>'
