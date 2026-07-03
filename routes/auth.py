# -*- coding: utf-8 -*-
"""
认证路由 - 登录/注册/登出
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from models import db
from models.user import User

auth_bp = Blueprint('auth', __name__, template_folder='../templates')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        if not username or not password:
            flash('请输入用户名和密码', 'warning')
            return render_template('auth/login.html')

        user = User.query.filter_by(username=username).first()

        if user is None or not user.check_password(password):
            flash('用户名或密码错误', 'danger')
            return render_template('auth/login.html')

        if not user.is_active:
            flash('账号已被禁用，请联系管理员', 'danger')
            return render_template('auth/login.html')

        login_user(user, remember=True)

        # 更新最后登录时间
        from datetime import datetime
        user.last_login = datetime.now()
        db.session.commit()

        next_page = request.args.get('next')
        if next_page:
            return redirect(next_page)
        return redirect(url_for('dashboard.index'))

    return render_template('auth/login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('已成功退出登录', 'info')
    return redirect(url_for('auth.login'))


@auth_bp.route('/profile')
@login_required
def profile():
    return render_template('auth/profile.html', user=current_user)


@auth_bp.route('/change_password', methods=['POST'])
@login_required
def change_password():
    old_pwd = request.form.get('old_password', '')
    new_pwd = request.form.get('new_password', '')
    confirm_pwd = request.form.get('confirm_password', '')

    if not current_user.check_password(old_pwd):
        flash('原密码错误', 'danger')
        return redirect(url_for('auth.profile'))

    if len(new_pwd) < 6:
        flash('新密码长度不能少于6位', 'warning')
        return redirect(url_for('auth.profile'))

    if new_pwd != confirm_pwd:
        flash('两次输入的新密码不一致', 'warning')
        return redirect(url_for('auth.profile'))

    current_user.set_password(new_pwd)
    db.session.commit()
    flash('密码修改成功', 'success')
    return redirect(url_for('auth.profile'))