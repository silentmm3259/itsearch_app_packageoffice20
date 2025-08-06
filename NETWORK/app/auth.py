import logging
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from .models import User, db

# تنظیم لاگر برای ورود
login_logger = logging.getLogger('login')
handler = logging.FileHandler('NETWORK/LOG/login.log', encoding='utf-8')
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
handler.setFormatter(formatter)
if not login_logger.hasHandlers():
    login_logger.addHandler(handler)
login_logger.setLevel(logging.INFO)

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            session['user_id'] = user.id
            session['role'] = user.role
            flash('ورود موفقیت‌آمیز بود. (منشا: ورود)', 'success')
            login_logger.info(f"ورود موفق: {username}")
            return redirect(url_for('views.dashboard'))
        else:
            flash('خطا در ورود: نام کاربری یا رمز عبور اشتباه است. (منشا: ورود)', 'danger')
            login_logger.warning(f"ورود ناموفق: {username}")
    return render_template('login.html')

@auth_bp.route('/logout')
def logout():
    user = session.get('user_id', 'unknown')
    session.clear()
    flash('شما با موفقیت خارج شدید. (منشا: خروج)', 'info')
    login_logger.info(f"خروج کاربر: {user}")
    return redirect(url_for('auth.login'))



