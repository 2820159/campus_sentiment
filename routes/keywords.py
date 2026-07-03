# -*- coding: utf-8 -*-
"""
关键词管理路由 - CRUD/统计
"""
from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db
from models.keyword import Keyword
from sqlalchemy import func

keywords_bp = Blueprint('keywords', __name__, template_folder='../templates')


@keywords_bp.route('/')
@login_required
def index():
    page = request.args.get('page', 1, type=int)
    category = request.args.get('category', '')
    level = request.args.get('level', '')

    query = Keyword.query

    if category:
        query = query.filter_by(category=category)
    if level:
        query = query.filter_by(level=level)

    pagination = query.order_by(Keyword.hit_count.desc()).paginate(
        page=page, per_page=15, error_out=False
    )
    keywords = pagination.items

    # 分类统计
    categories = db.session.query(
        Keyword.category, func.count(Keyword.id).label('count')
    ).group_by(Keyword.category).all()

    return render_template('keywords/index.html',
                         keywords=keywords,
                         pagination=pagination,
                         categories=categories,
                         current_filters={'category': category, 'level': level})


@keywords_bp.route('/add', methods=['POST'])
@login_required
def add():
    if not current_user.is_analyst:
        flash('没有权限执行此操作', 'danger')
        return redirect(url_for('keywords.index'))

    keyword = request.form.get('keyword', '').strip()
    category = request.form.get('category', '其他')
    level = request.form.get('level', 'notice')

    if not keyword:
        flash('请输入关键词', 'warning')
        return redirect(url_for('keywords.index'))

    existing = Keyword.query.filter_by(keyword=keyword).first()
    if existing:
        flash('关键词已存在', 'warning')
        return redirect(url_for('keywords.index'))

    kw = Keyword(
        keyword=keyword,
        category=category,
        level=level,
        created_by=current_user.id
    )
    db.session.add(kw)
    db.session.commit()
    flash('关键词已添加', 'success')
    return redirect(url_for('keywords.index'))


@keywords_bp.route('/<int:kw_id>/edit', methods=['POST'])
@login_required
def edit(kw_id):
    if not current_user.is_analyst:
        flash('没有权限执行此操作', 'danger')
        return redirect(url_for('keywords.index'))

    kw = Keyword.query.get_or_404(kw_id)
    kw.keyword = request.form.get('keyword', kw.keyword).strip()
    kw.category = request.form.get('category', kw.category)
    kw.level = request.form.get('level', kw.level)
    kw.is_active = request.form.get('is_active', '1') == '1'

    db.session.commit()
    flash('关键词已更新', 'success')
    return redirect(url_for('keywords.index'))


@keywords_bp.route('/<int:kw_id>/toggle', methods=['POST'])
@login_required
def toggle(kw_id):
    if not current_user.is_analyst:
        return jsonify({'success': False, 'message': '无权限'})

    kw = Keyword.query.get_or_404(kw_id)
    kw.is_active = not kw.is_active
    db.session.commit()
    return jsonify({
        'success': True,
        'is_active': kw.is_active,
        'message': '已启用' if kw.is_active else '已禁用'
    })


@keywords_bp.route('/<int:kw_id>/delete', methods=['POST'])
@login_required
def delete(kw_id):
    if not current_user.is_admin:
        flash('没有权限执行此操作', 'danger')
        return redirect(url_for('keywords.index'))

    kw = Keyword.query.get_or_404(kw_id)
    db.session.delete(kw)
    db.session.commit()
    flash('关键词已删除', 'success')
    return redirect(url_for('keywords.index'))


@keywords_bp.route('/api/stats')
@login_required
def api_stats():
    """API: 获取关键词统计"""
    total = Keyword.query.count()
    active = Keyword.query.filter_by(is_active=True).count()
    total_hits = db.session.query(func.sum(Keyword.hit_count)).scalar() or 0
    danger = Keyword.query.filter_by(level='danger', is_active=True).count()
    warning = Keyword.query.filter_by(level='warning', is_active=True).count()
    notice = Keyword.query.filter_by(level='notice', is_active=True).count()

    return jsonify({
        'total': total,
        'active': active,
        'total_hits': total_hits,
        'danger': danger,
        'warning': warning,
        'notice': notice
    })


