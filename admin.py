import psycopg2
from flask import render_template, request, redirect, url_for, session, flash
from db import connect_db
from models import User
from app import app


@app.route('/admin/users')
def admin_users():
    if session.get('role') != 'admin':
        flash('Недостаточно прав', 'warning')
        return redirect(url_for('catalog'))

    # ORM: получаем список всех пользователей
    users = User.query.order_by(User.id).all()
    return render_template('admin_users.html', users=users)


@app.route('/admin/user/<int:user_id>/set_role', methods=['POST'])
def admin_set_role(user_id):
    if session.get('role') != 'admin':
        return redirect(url_for('login'))

    new_role = request.form.get('role')
    if new_role not in ('customer', 'manager', 'admin'):
        flash('Недопустимая роль', 'danger')
        return redirect(url_for('admin_users'))

    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute('CALL p_set_user_role_GulunovTG_A_07_24(%s, %s)', (user_id, new_role))
        conn.commit()
        flash('Роль пользователя изменена', 'success')
    except psycopg2.Error as e:
        conn.rollback()
        flash(e.diag.message_primary or str(e), 'danger')
    finally:
        cur.close()
        conn.close()

    return redirect(url_for('admin_users'))


@app.route('/admin/user/<int:user_id>/delete', methods=['POST'])
def admin_delete_user(user_id):
    if session.get('role') != 'admin':
        return redirect(url_for('login'))

    # Защита: админ не должен удалить сам себя
    if user_id == session.get('user_id'):
        flash('Нельзя удалить самого себя', 'danger')
        return redirect(url_for('admin_users'))

    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute('CALL p_delete_user_GulunovTG_A_07_24(%s)', (user_id,))
        conn.commit()
        flash('Пользователь удалён или перемещён в архив', 'success')
    except psycopg2.Error as e:
        conn.rollback()
        flash(e.diag.message_primary or str(e), 'danger')
    finally:
        cur.close()
        conn.close()

    return redirect(url_for('admin_users'))


@app.route('/admin/revenue')
def admin_revenue():
    if session.get('role') != 'admin':
        flash('Недостаточно прав', 'warning')
        return redirect(url_for('catalog'))

    date_from = request.args.get('date_from', '')
    date_to = request.args.get('date_to', '')
    rows = []
    total = 0

    if date_from and date_to:
        conn = connect_db()
        cur = conn.cursor()
        cur.execute(
            'SELECT * FROM f_revenue_by_period_GulunovTG_A_07_24('
            '%s::timestamptz, (%s::date + 1)::timestamptz)',
            (date_from, date_to))
        rows = cur.fetchall()
        cur.close()
        conn.close()

        for r in rows:
            total = total + r['revenue']

    return render_template('admin_revenue.html', rows=rows, total=total,
                           date_from=date_from, date_to=date_to)
