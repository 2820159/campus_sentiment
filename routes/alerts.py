# -*- coding: utf-8 -*-
"""
预警路由 - 预警列表/处理/统计
"""
from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db
from models.keyword import Alert
from sqlalchemy import func
from datetime import datetime

alerts_bp = Blueprint('alerts', __name__, template_folder='../templates')


@alerts_bp.route('/')
@login_required
def index():
    page = request.args.get('page', 1, type=int)
    status = request.args.get('status', '')
    level = request.args.get('level', '')

    query = Alert.query

    if status:
        query = query.filter_by(status=status)
    if level:
        query = query.filter_by(level=level)

    pagination = query.order_by(Alert.alert_time.desc()).paginate(
        page=page, per_page=15, error_out=False
    )
    alerts = pagination.items

    # 统计
    total_pending = Alert.query.filter_by(status='pending').count()
    total_handling = Alert.query.filter_by(status='handling').count()
    total_resolved = Alert.query.filter_by(status='resolved').count()
    danger_count = Alert.query.filter_by(level='danger', status='pending').count()

    return render_template('alerts/index.html',
                         alerts=alerts,
                         pagination=pagination,
                         total_pending=total_pending,
                         total_handling=total_handling,
                         total_resolved=total_resolved,
                         danger_count=danger_count,
                         current_filters={'status': status, 'level': level})


@alerts_bp.route('/<int:alert_id>')
@login_required
def detail(alert_id):
    alert = Alert.query.get_or_404(alert_id)
    # 获取关联帖子
    from models.post import Post
    post = Post.query.get(alert.post_id)
    return render_template('alerts/detail.html', alert=alert, post=post)


@alerts_bp.route('/<int:alert_id>/handle', methods=['POST'])
@login_required
def handle(alert_id):
    if not current_user.is_analyst:
        flash('没有权限执行此操作', 'danger')
        return redirect(url_for('alerts.index'))

    alert = Alert.query.get_or_404(alert_id)
    action = request.form.get('action', '')

    if action == 'start':
        alert.status = 'handling'
        alert.handler_id = current_user.id
    elif action == 'resolve':
        alert.status = 'resolved'
        alert.handler_id = current_user.id
        alert.handle_note = request.form.get('handle_note', '')
        alert.handle_time = datetime.now()
    elif action == 'reopen':
        alert.status = 'pending'
        alert.handler_id = None
        alert.handle_note = None
        alert.handle_time = None

    db.session.commit()
    flash('预警状态已更新', 'success')
    return redirect(url_for('alerts.detail', alert_id=alert_id))


@alerts_bp.route('/api/stats')
@login_required
def api_stats():
    """API: 获取预警统计"""
    pending = Alert.query.filter_by(status='pending').count()
    handling = Alert.query.filter_by(status='handling').count()
    resolved = Alert.query.filter_by(status='resolved').count()
    danger = Alert.query.filter_by(level='danger').count()
    warning = Alert.query.filter_by(level='warning').count()
    notice = Alert.query.filter_by(level='notice').count()

    return jsonify({
        'pending': pending,
        'handling': handling,
        'resolved': resolved,
        'danger': danger,
        'warning': warning,
        'notice': notice
    })