# -*- coding: utf-8 -*-
"""
数据采集路由 - 手动触发采集
"""
from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for
from flask_login import login_required, current_user
from models import db
from models.post import Post
from models.keyword import Keyword, Alert
from services.crawler import crawl_and_save

crawl_bp = Blueprint('crawl', __name__, template_folder='../templates')


@crawl_bp.route('/')
@login_required
def index():
    # 获取采集统计
    total_posts = Post.query.count()
    # 获取模拟数据数量
    from services.crawler import MOCK_DATA
    mock_count = len(MOCK_DATA)
    return render_template('crawl/index.html',
                         total_posts=total_posts,
                         mock_count=mock_count)


@crawl_bp.route('/run', methods=['POST'])
@login_required
def run():
    if not current_user.is_analyst:
        flash('没有权限执行此操作', 'danger')
        return redirect(url_for('crawl.index'))

    try:
        from app import create_app
        app = create_app('development')
        saved_count = crawl_and_save(app, db, Post, Keyword, Alert)
        if saved_count > 0:
            flash(f'数据采集完成，成功保存 {saved_count} 条新数据', 'success')
        else:
            flash('没有新的数据需要采集（所有数据已存在）', 'info')
    except Exception as e:
        flash(f'数据采集失败：{str(e)}', 'danger')

    return redirect(url_for('crawl.index'))