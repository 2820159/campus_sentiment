# -*- coding: utf-8 -*-
"""
报告管理路由 - 生成/查看/删除
"""
from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db
from models.post import Post
from models.report import Report
from sqlalchemy import func
from datetime import datetime, date, timedelta

reports_bp = Blueprint('reports', __name__, template_folder='../templates')


@reports_bp.route('/')
@login_required
def index():
    page = request.args.get('page', 1, type=int)
    report_type = request.args.get('report_type', '')

    query = Report.query
    if report_type:
        query = query.filter_by(report_type=report_type)

    pagination = query.order_by(Report.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    reports = pagination.items

    return render_template('reports/index.html',
                         reports=reports,
                         pagination=pagination,
                         current_type=report_type)


@reports_bp.route('/<int:report_id>')
@login_required
def detail(report_id):
    report = Report.query.get_or_404(report_id)
    return render_template('reports/detail.html', report=report)


@reports_bp.route('/generate', methods=['POST'])
@login_required
def generate():
    if not current_user.is_analyst:
        flash('没有权限执行此操作', 'danger')
        return redirect(url_for('reports.index'))

    report_type = request.form.get('report_type', 'daily')
    days_map = {'daily': 1, 'weekly': 7, 'monthly': 30}
    days = days_map.get(report_type, 1)

    end_date = date.today()
    start_date = end_date - timedelta(days=days)

    # 统计该时间段内的数据
    posts = Post.query.filter(
        Post.publish_time >= datetime.combine(start_date, datetime.min.time()),
        Post.publish_time <= datetime.combine(end_date, datetime.max.time())
    ).all()

    total = len(posts)
    positive = sum(1 for p in posts if p.sentiment == 'positive')
    negative = sum(1 for p in posts if p.sentiment == 'negative')
    neutral = sum(1 for p in posts if p.sentiment == 'neutral')

    positive_rate = round(positive / total * 100, 1) if total > 0 else 0
    negative_rate = round(negative / total * 100, 1) if total > 0 else 0
    neutral_rate = round(neutral / total * 100, 1) if total > 0 else 0

    # 主题分布
    topic_stats = db.session.query(
        Post.topic, func.count(Post.id).label('count')
    ).filter(
        Post.publish_time >= datetime.combine(start_date, datetime.min.time()),
        Post.publish_time <= datetime.combine(end_date, datetime.max.time())
    ).group_by(Post.topic).order_by(func.count(Post.id).desc()).all()

    # 来源分布
    source_stats = db.session.query(
        Post.source, func.count(Post.id).label('count')
    ).filter(
        Post.publish_time >= datetime.combine(start_date, datetime.min.time()),
        Post.publish_time <= datetime.combine(end_date, datetime.max.time())
    ).group_by(Post.source).order_by(func.count(Post.id).desc()).all()

    # 生成报告标题
    type_labels = {'daily': '日报', 'weekly': '周报', 'monthly': '月报'}
    title = f"校园舆情{type_labels.get(report_type, '报告')} ({start_date} ~ {end_date})"

    # 构建报告内容(HTML)
    content_parts = [f'<h3>一、概述</h3>']
    content_parts.append(f'<p>本报告统计了{start_date}至{end_date}期间的校园舆情数据，共采集到{total}条相关舆情信息。</p>')

    content_parts.append('<h3>二、情感分析</h3>')
    content_parts.append(f'<p>正面舆情占比：{positive_rate}%（{positive}条）</p>')
    content_parts.append(f'<p>负面舆情占比：{negative_rate}%（{negative}条）</p>')
    content_parts.append(f'<p>中性舆情占比：{neutral_rate}%（{neutral}条）</p>')

    content_parts.append('<h3>三、主题分布</h3>')
    content_parts.append('<ul>')
    for topic, count in topic_stats:
        if topic:
            content_parts.append(f'<li>{topic}：{count}条（{round(count/total*100,1) if total > 0 else 0}%）</li>')
    content_parts.append('</ul>')

    content_parts.append('<h3>四、来源分布</h3>')
    content_parts.append('<ul>')
    for source, count in source_stats:
        if source:
            content_parts.append(f'<li>{source}：{count}条</li>')
    content_parts.append('</ul>')

    content_parts.append('<h3>五、总结与建议</h3>')
    if negative_rate > 30:
        content_parts.append('<p class="text-danger">负面舆情占比较高，建议相关部门密切关注并及时应对。</p>')
    elif negative_rate > 15:
        content_parts.append('<p class="text-warning">存在一定比例的负面舆情，建议持续关注并做好引导工作。</p>')
    else:
        content_parts.append('<p class="text-success">校园舆情整体平稳，正面舆情占主导地位。</p>')

    content = '\n'.join(content_parts)

    report = Report(
        title=title,
        summary=f"共采集{total}条舆情数据，正面{positive_rate}%，负面{negative_rate}%，中性{neutral_rate}%",
        content=content,
        report_type=report_type,
        start_date=start_date,
        end_date=end_date,
        total_posts=total,
        positive_rate=positive_rate,
        negative_rate=negative_rate,
        neutral_rate=neutral_rate,
        created_by=current_user.id
    )
    db.session.add(report)
    db.session.commit()

    flash(f'{type_labels.get(report_type, "")}生成成功', 'success')
    return redirect(url_for('reports.detail', report_id=report.id))


@reports_bp.route('/<int:report_id>/delete', methods=['POST'])
@login_required
def delete(report_id):
    if not current_user.is_analyst:
        flash('没有权限执行此操作', 'danger')
        return redirect(url_for('reports.index'))

    report = Report.query.get_or_404(report_id)
    db.session.delete(report)
    db.session.commit()
    flash('报告已删除', 'success')
    return redirect(url_for('reports.index'))