# -*- coding: utf-8 -*-
"""
分析路由 - 情感分析/主题分析/趋势分析
"""
from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from models import db
from models.post import Post
from sqlalchemy import func
from datetime import datetime, timedelta

analysis_bp = Blueprint('analysis', __name__, template_folder='../templates')


@analysis_bp.route('/sentiment')
@login_required
def sentiment():
    """情感分析页面"""
    # 总体情感分布
    sentiment_stats = db.session.query(
        Post.sentiment, func.count(Post.id).label('count')
    ).group_by(Post.sentiment).all()

    sentiment_data = {s: 0 for s in ['positive', 'negative', 'neutral']}
    for s, c in sentiment_stats:
        sentiment_data[s] = c

    # 各主题的情感分布
    topics = db.session.query(Post.topic).distinct().all()
    topic_sentiment = []
    for (topic,) in topics:
        if not topic:
            continue
        stats = db.session.query(
            Post.sentiment, func.count(Post.id).label('count')
        ).filter_by(topic=topic).group_by(Post.sentiment).all()
        item = {'topic': topic, 'positive': 0, 'negative': 0, 'neutral': 0}
        for s, c in stats:
            item[s] = c
        topic_sentiment.append(item)

    # 各来源的情感分布
    sources = db.session.query(Post.source).distinct().all()
    source_sentiment = []
    for (source,) in sources:
        if not source:
            continue
        stats = db.session.query(
            Post.sentiment, func.count(Post.id).label('count')
        ).filter_by(source=source).group_by(Post.sentiment).all()
        item = {'source': source, 'positive': 0, 'negative': 0, 'neutral': 0}
        for s, c in stats:
            item[s] = c
        source_sentiment.append(item)

    return render_template('analysis/sentiment.html',
                         sentiment_data=sentiment_data,
                         topic_sentiment=topic_sentiment,
                         source_sentiment=source_sentiment)


@analysis_bp.route('/topic')
@login_required
def topic():
    """主题分析页面"""
    # 主题分布
    topic_stats = db.session.query(
        Post.topic, func.count(Post.id).label('count')
    ).group_by(Post.topic).order_by(func.count(Post.id).desc()).all()

    # 各主题下的情感分布
    topic_sentiment = []
    for topic, count in topic_stats:
        if not topic:
            continue
        pos = Post.query.filter_by(topic=topic, sentiment='positive').count()
        neg = Post.query.filter_by(topic=topic, sentiment='negative').count()
        neu = Post.query.filter_by(topic=topic, sentiment='neutral').count()
        topic_sentiment.append({
            'topic': topic,
            'total': count,
            'positive': pos,
            'negative': neg,
            'neutral': neu,
        })

    # 各主题的热门帖子
    hot_posts = []
    for topic, _ in topic_stats[:5]:
        if not topic:
            continue
        posts = Post.query.filter_by(topic=topic).order_by(
            (Post.likes + Post.comments + Post.shares).desc()
        ).limit(3).all()
        hot_posts.append({'topic': topic, 'posts': posts})

    return render_template('analysis/topic.html',
                         topic_stats=topic_stats,
                         topic_sentiment=topic_sentiment,
                         hot_posts=hot_posts)


@analysis_bp.route('/trend')
@login_required
def trend():
    """趋势分析页面"""
    days = request.args.get('days', 30, type=int)
    if days not in [7, 14, 30, 90]:
        days = 30

    # 每日数据量趋势
    daily_trend = []
    for i in range(days - 1, -1, -1):
        date = datetime.now().date() - timedelta(days=i)
        day_start = datetime.combine(date, datetime.min.time())
        day_end = datetime.combine(date, datetime.max.time())

        posts = Post.query.filter(
            Post.publish_time.between(day_start, day_end)
        ).all()

        pos = sum(1 for p in posts if p.sentiment == 'positive')
        neg = sum(1 for p in posts if p.sentiment == 'negative')
        neu = sum(1 for p in posts if p.sentiment == 'neutral')

        daily_trend.append({
            'date': date.strftime('%m-%d'),
            'total': len(posts),
            'positive': pos,
            'negative': neg,
            'neutral': neu,
        })

    # 每周趋势
    weekly_trend = []
    for i in range(12):  # 近12周
        end_date = datetime.now().date() - timedelta(weeks=i)
        start_date = end_date - timedelta(days=6)
        week_start = datetime.combine(start_date, datetime.min.time())
        week_end = datetime.combine(end_date, datetime.max.time())

        count = Post.query.filter(
            Post.publish_time.between(week_start, week_end)
        ).count()

        weekly_trend.append({
            'week': f'{start_date.month}/{start_date.day}-{end_date.month}/{end_date.day}',
            'count': count
        })
    weekly_trend.reverse()

    return render_template('analysis/trend.html',
                         daily_trend=daily_trend,
                         weekly_trend=weekly_trend,
                         days=days)


@analysis_bp.route('/api/trend_data')
@login_required
def api_trend_data():
    """API: 获取趋势数据"""
    days = request.args.get('days', 30, type=int)

    data = []
    for i in range(days - 1, -1, -1):
        date = datetime.now().date() - timedelta(days=i)
        count = Post.query.filter(
            func.date(Post.publish_time) == date
        ).count()
        data.append({
            'date': date.strftime('%Y-%m-%d'),
            'count': count
        })

    return jsonify(data)