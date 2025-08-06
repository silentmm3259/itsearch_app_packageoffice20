import logging
from flask import Blueprint, render_template, session, redirect, url_for, flash, request
from .models import User, db, Room

# تنظیم لاگر برای داشبورد
dashboard_logger = logging.getLogger('dashboard')
handler = logging.FileHandler('NETWORK/LOG/dashboard.log', encoding='utf-8')
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
handler.setFormatter(formatter)
if not dashboard_logger.hasHandlers():
    dashboard_logger.addHandler(handler)
dashboard_logger.setLevel(logging.INFO)

views_bp = Blueprint('views', __name__)

@views_bp.route('/')
def home():
    return redirect(url_for('auth.login'))

@views_bp.route('/dashboard')
def dashboard():
    if 'user_id' not in session or session.get('role') != 'root':
        flash('دسترسی فقط برای یوزر ROOT مجاز است. (منشا: داشبورد)', 'danger')
        dashboard_logger.warning('دسترسی غیرمجاز به داشبورد')
        return redirect(url_for('auth.login'))
    dashboard_logger.info(f"دسترسی موفق به داشبورد توسط کاربر: {session.get('user_id')}")
    return render_template('dashboard.html')

@views_bp.route('/users')
def user_management():
    if 'user_id' not in session or session.get('role') != 'root':
        flash('دسترسی فقط برای یوزر ROOT مجاز است. (منشا: مدیریت کاربران)', 'danger')
        dashboard_logger.warning('دسترسی غیرمجاز به مدیریت کاربران')
        return redirect(url_for('auth.login'))
    users = User.query.all()
    return render_template('user_management.html', users=users)

@views_bp.route('/users/add', methods=['GET', 'POST'])
def add_user():
    if 'user_id' not in session or session.get('role') != 'root':
        flash('دسترسی فقط برای یوزر ROOT مجاز است. (منشا: افزودن کاربر)', 'danger')
        dashboard_logger.warning('دسترسی غیرمجاز به افزودن کاربر')
        return redirect(url_for('auth.login'))
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        role = request.form.get('role', 'guest')
        is_active = request.form.get('is_active') == 'on'
        # اعتبارسنجی ساده
        if not username or not password:
            flash('نام کاربری و رمز عبور الزامی است.', 'danger')
            return redirect(url_for('views.add_user'))
        if User.query.filter_by(username=username).first():
            flash('این نام کاربری قبلاً ثبت شده است.', 'danger')
            return redirect(url_for('views.add_user'))
        new_user = User(username=username, role=role, is_active=is_active)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        dashboard_logger.info(f"افزودن کاربر جدید: {username} (نقش: {role}) توسط {session.get('user_id')}")
        flash('کاربر جدید با موفقیت افزوده شد.', 'success')
        return redirect(url_for('views.user_management'))
    return render_template('add_user.html')

@views_bp.route('/users/edit/<int:user_id>', methods=['GET', 'POST'])
def edit_user(user_id):
    if 'user_id' not in session or session.get('role') != 'root':
        flash('دسترسی فقط برای یوزر ROOT مجاز است. (منشا: ویرایش کاربر)', 'danger')
        dashboard_logger.warning('دسترسی غیرمجاز به ویرایش کاربر')
        return redirect(url_for('auth.login'))
    user = User.query.get_or_404(user_id)
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        role = request.form.get('role', 'guest')
        is_active = request.form.get('is_active') == 'on'
        if not username:
            flash('نام کاربری الزامی است.', 'danger')
            return redirect(url_for('views.edit_user', user_id=user_id))
        if User.query.filter(User.username == username, User.id != user_id).first():
            flash('این نام کاربری قبلاً ثبت شده است.', 'danger')
            return redirect(url_for('views.edit_user', user_id=user_id))
        user.username = username
        user.role = role
        user.is_active = is_active
        if password:
            user.set_password(password)
        db.session.commit()
        dashboard_logger.info(f"ویرایش کاربر: {username} (ID: {user_id}) توسط {session.get('user_id')}")
        flash('اطلاعات کاربر با موفقیت ویرایش شد.', 'success')
        return redirect(url_for('views.user_management'))
    return render_template('edit_user.html', user=user)

@views_bp.route('/users/delete/<int:user_id>')
def delete_user(user_id):
    if 'user_id' not in session or session.get('role') != 'root':
        flash('دسترسی فقط برای یوزر ROOT مجاز است. (منشا: حذف کاربر)', 'danger')
        dashboard_logger.warning('دسترسی غیرمجاز به حذف کاربر')
        return redirect(url_for('auth.login'))
    user = User.query.get_or_404(user_id)
    if user.role == 'root':
        flash('حذف کاربر root مجاز نیست.', 'danger')
        return redirect(url_for('views.user_management'))
    db.session.delete(user)
    db.session.commit()
    dashboard_logger.info(f"حذف کاربر: {user.username} (ID: {user_id}) توسط {session.get('user_id')}")
    flash('کاربر با موفقیت حذف شد.', 'success')
    return redirect(url_for('views.user_management'))

@views_bp.route('/users/toggle/<int:user_id>')
def toggle_user(user_id):
    if 'user_id' not in session or session.get('role') != 'root':
        flash('دسترسی فقط برای یوزر ROOT مجاز است. (منشا: قفل/فعال‌سازی کاربر)', 'danger')
        dashboard_logger.warning('دسترسی غیرمجاز به قفل/فعال‌سازی کاربر')
        return redirect(url_for('auth.login'))
    user = User.query.get_or_404(user_id)
    if user.role == 'root':
        flash('قفل/فعال‌سازی کاربر root مجاز نیست.', 'danger')
        return redirect(url_for('views.user_management'))
    user.is_active = not user.is_active
    db.session.commit()
    dashboard_logger.info(f"تغییر وضعیت کاربر: {user.username} (ID: {user_id}) توسط {session.get('user_id')}")
    flash(f"وضعیت کاربر به {'فعال' if user.is_active else 'غیرفعال'} تغییر یافت.", 'info')
    return redirect(url_for('views.user_management'))

@views_bp.route('/rooms')
def room_list():
    if 'user_id' not in session or session.get('role') not in ['root', 'admin']:
        flash('دسترسی فقط برای کاربران ریشه یا ادمین مجاز است. (منشا: لیست اتاق‌ها)', 'danger')
        dashboard_logger.warning('دسترسی غیرمجاز به لیست اتاق‌ها')
        return redirect(url_for('auth.login'))
    rooms = Room.query.all()
    return render_template('room_list.html', rooms=rooms)

@views_bp.route('/rooms/add', methods=['GET', 'POST'])
def add_room():
    if 'user_id' not in session or session.get('role') not in ['root', 'admin']:
        flash('دسترسی فقط برای کاربران ریشه یا ادمین مجاز است. (منشا: افزودن اتاق)', 'danger')
        dashboard_logger.warning('دسترسی غیرمجاز به افزودن اتاق')
        return redirect(url_for('auth.login'))
    if request.method == 'POST':
        room_number = request.form.get('room_number', '').strip()
        switch_number = request.form.get('switch_number', '').strip()
        port_number = request.form.get('port_number', '').strip()
        data_center_number = request.form.get('data_center_number', '').strip()
        corridor = request.form.get('corridor', '').strip()
        floor = request.form.get('floor', '').strip()
        photo_path = request.form.get('photo_path', '').strip()
        patch_panel = request.form.get('patch_panel', '').strip()
        # اعتبارسنجی کامل
        errors = []
        # ۱. فیلدهای اجباری
        if not (room_number and switch_number and port_number and corridor and floor):
            errors.append('پر کردن فیلدهای ستاره‌دار الزامی است.')
        # ۲. شماره اتاق باید سه رقمی و فقط عدد باشد
        if not room_number.isdigit() or len(room_number) != 3:
            errors.append('شماره اتاق باید سه رقمی و فقط عدد باشد.')
        # ۳. شماره اتاق باید با طبقه و راهرو مطابقت داشته باشد
        if room_number and floor and corridor and room_number.isdigit() and len(room_number) == 3:
            if room_number[0] != floor or room_number[1] != corridor:
                errors.append('شماره اتاق باید با طبقه و راهرو مطابقت داشته باشد (رقم اول = طبقه، رقم دوم = راهرو).')
        # ۴. شماره پورت باید بین ۱ تا ۴۸ باشد
        if not port_number.isdigit() or not (1 <= int(port_number) <= 48):
            errors.append('شماره پورت باید عددی بین ۱ تا ۴۸ باشد.')
        # ۵. corridor و floor باید عدد باشند و در بازه مجاز
        if not corridor.isdigit() or not (1 <= int(corridor) <= 7):
            errors.append('راهرو باید عددی بین ۱ تا ۷ باشد.')
        if not floor.isdigit() or not (1 <= int(floor) <= 6):
            errors.append('طبقه باید عددی بین ۱ تا ۶ باشد.')
        # ۶. data_center_number اگر وارد شده باید عدد باشد
        if data_center_number and not data_center_number.isdigit():
            errors.append('شماره دیتاسنتر باید عدد باشد.')
        # ۷. حداکثر ۱۰ ورودی برای هر شماره اتاق
        if room_number and Room.query.filter_by(room_number=room_number).count() >= 10:
            errors.append(f'حداکثر ۱۰ ورودی برای اتاق {room_number} مجاز است.')
        # ۸. شماره اتاق تکراری نباشد
        if Room.query.filter_by(room_number=room_number).first():
            errors.append('این شماره اتاق قبلاً ثبت شده است.')
        # ۹. ترکیب سوئیچ و پورت تکراری نباشد
        if Room.query.filter_by(switch_number=switch_number, port_number=port_number).first():
            errors.append('ترکیب سوئیچ و پورت قبلاً ثبت شده است.')
        # ثبت خطاها در لاگ
        if errors:
            for err in errors:
                dashboard_logger.error(f"خطا در افزودن اتاق: {err}")
            flash('\n'.join(errors), 'danger')
            return redirect(url_for('views.add_room'))
        try:
            new_room = Room(
                room_number=room_number,
                switch_number=switch_number,
                port_number=int(port_number),
                data_center_number=data_center_number,
                corridor=int(corridor),
                floor=int(floor),
                photo_path=photo_path or None,
                patch_panel=patch_panel or None
            )
            db.session.add(new_room)
            db.session.commit()
            dashboard_logger.info(f"افزودن اتاق جدید: {room_number} توسط {session.get('user_id')}")
            flash('اتاق جدید با موفقیت افزوده شد.', 'success')
            return redirect(url_for('views.room_list'))
        except Exception as e:
            db.session.rollback()
            dashboard_logger.error(f"خطا در افزودن اتاق: {e}")
            flash('خطا در افزودن اتاق. لطفاً ورودی‌ها را بررسی کنید.', 'danger')
            return redirect(url_for('views.add_room'))
    return render_template('add_room.html')

@views_bp.route('/logs')
def view_logs():
    if 'user_id' not in session or session.get('role') != 'root':
        flash('دسترسی فقط برای یوزر ROOT مجاز است. (منشا: مشاهده لاگ‌ها)', 'danger')
        dashboard_logger.warning('دسترسی غیرمجاز به مشاهده لاگ‌ها')
        return redirect(url_for('auth.login'))
    try:
        with open('NETWORK/LOG/dashboard.log', encoding='utf-8') as f:
            dashboard_log = f.read()[-10000:]
    except Exception as e:
        dashboard_log = f'خطا در خواندن dashboard.log: {e}'
    try:
        with open('LOG/errors.log', encoding='utf-8') as f:
            errors_log = f.read()[-10000:]
    except Exception as e:
        errors_log = f'خطا در خواندن errors.log: {e}'
    return render_template('view_logs.html', dashboard_log=dashboard_log, errors_log=errors_log)



