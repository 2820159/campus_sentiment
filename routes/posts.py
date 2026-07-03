# -*- coding: utf-8 -*-
"""
舆情数据路由 - 列表/详情/搜索/删除
"""
from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db
from models.post import Post
from models.keyword import Alert
from sqlalchemy import func, desc

posts_bp = Blueprint('posts', __name__, template_folder='../templates')


@posts_bp.route('/')
@login_required
def index():
    page = request.args.get('page', 1, type=int)
    sentiment = request.args.get('sentiment', '')
    source = request.args.get('source', '')
    topic = request.args.get('topic', '')
    status = request.args.get('status', '')
    keyword = request.args.get('keyword', '')

    query = Post.query

    if sentiment:
        query = query.filter_by(sentiment=sentiment)
    if source:
        query = query.filter_by(source=source)
    if topic:
        query = query.filter_by(topic=topic)
    if status:
        query = query.filter_by(status=status)
    if keyword:
        query = query.filter(
            Post.title.contains(keyword) | Post.content.contains(keyword)
        )

    pagination = query.order_by(Post.publish_time.desc()).paginate(
        page=page, per_page=15, error_out=False
    )
    posts = pagination.items

    # 获取筛选选项
    sources = [s[0] for s in db.session.query(Post.source).distinct().all()]
    topics = [t[0] for t in db.session.query(Post.topic).distinct().all() if t[0]]

    return render_template('posts/index.html',
                         posts=posts,
                         pagination=pagination,
                         sources=sources,
                         topics=topics,
                         current_filters={
                             'sentiment': sentiment,
                             'source': source,
                             'topic': topic,
                             'status': status,
                             'keyword': keyword
                         })


@posts_bp.route('/<int:post_id>')
@login_required
def detail(post_id):
    post = Post.query.get_or_404(post_id)
    # 获取相关预警
    alerts = Alert.query.filter_by(post_id=post_id).all()
    return render_template('posts/detail.html', post=post, alerts=alerts)


@posts_bp.route('/<int:post_id>/delete', methods=['POST'])
@login_required
def delete(post_id):
    if not current_user.is_analyst:
        flash('没有权限执行此操作', 'danger')
        return redirect(url_for('posts.index'))

    post = Post.query.get_or_404(post_id)
    # 删除相关预警
    Alert.query.filter_by(post_id=post_id).delete()
    db.session.delete(post)
    db.session.commit()
    flash('舆情数据已删除', 'success')
    return redirect(url_for('posts.index'))


@posts_bp.route('/<int:post_id>/mark_processed', methods=['POST'])
@login_required
def mark_processed(post_id):
    if not current_user.is_analyst:
        flash('没有权限执行此操作', 'danger')
        return redirect(url_for('posts.index'))

    post = Post.query.get_or_404(post_id)
    post.is_processed = True
    db.session.commit()
    flash('已标记为已处理', 'success')
    return redirect(url_for('posts.detail', post_id=post_id))


@posts_bp.route('/api/stats')
@login_required
def api_stats():
    """API: 获取统计数据"""
    total = Post.query.count()
    positive = Post.query.filter_by(sentiment='positive').count()
    negative = Post.query.filter_by(sentiment='negative').count()
    neutral = Post.query.filter_by(sentiment='neutral').count()

    return jsonify({
        'total': total,
        'positive': positive,
        'negative': negative,
        'neutral': neutral
    })