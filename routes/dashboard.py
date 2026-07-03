# -*- coding: utf-8 -*-
"""
仪表盘路由
"""
from flask import Blueprint, render_template
from flask_login import login_required, current_user
from models import db
from models.post import Post
from models.keyword import Keyword, Alert
from sqlalchemy import func
from datetime import datetime, timedelta

dashboard_bp = Blueprint('dashboard', __name__, template_folder='../templates')


@dashboard_bp.route('/')
@login_required
def index():
    # 统计数据
    total_posts = Post.query.count()
    today_date = datetime.now().date()
    today_posts = Post.query.filter(
        func.date(Post.publish_time) == today_date
    ).count()
    total_alerts = Alert.query.filter(Alert.status != 'resolved').count()
    pending_alerts = Alert.query.filter_by(status='pending').count()

    # 情感分布
    positive_count = Post.query.filter_by(sentiment='positive').count()
    negative_count = Post.query.filter_by(sentiment='negative').count()
    neutral_count = Post.query.filter_by(sentiment='neutral').count()

    # 主题分布
    topics = db.session.query(
        Post.topic, func.count(Post.id).label('count')
    ).group_by(Post.topic).order_by(func.count(Post.id).desc()).all()

    # 近7天数据趋势
    trend_data = []
    for i in range(6, -1, -1):
        date = datetime.now().date() - timedelta(days=i)
        count = Post.query.filter(
            func.date(Post.publish_time) == date
        ).count()
        trend_data.append({
            'date': date.strftime('%m-%d'),
            'count': count
        })

    # 最近预警
    recent_alerts = Alert.query.order_by(
        Alert.alert_time.desc()
    ).limit(10).all()

    # 来源分布
    sources = db.session.query(
        Post.source, func.count(Post.id).label('count')
    ).group_by(Post.source).order_by(func.count(Post.id).desc()).all()

    return render_template('dashboard/index.html',
                         total_posts=total_posts,
                         today_posts=today_posts,
                         total_alerts=total_alerts,
                         pending_alerts=pending_alerts,
                         positive_count=positive_count,
                         negative_count=negative_count,
                         neutral_count=neutral_count,
                         topics=topics,
                         trend_data=trend_data,
                         recent_alerts=recent_alerts,
                         sources=sources)