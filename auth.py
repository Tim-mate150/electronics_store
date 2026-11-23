import psycopg2
from flask import render_template, request, redirect, url_for, session, flash
from werkzeug.security import check_password_hash, generate_password_hash
from db import db, connect_db
from models import User
from app import app

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        login_value = request.form['login'].strip().lower()
        password = request.form['password']

        # ORM: SELECT ... WHERE login = ... AND is_deleted = false LIMIT 1
        user = User.query.filter_by(login=login_value, is_deleted=False).first()

        if user is None or not check_password_hash(user.password_hash, password):
            flash('Неверный логин или пароль', 'danger')
            return render_template('login.html')

        session['user_id'] = user.id
        session['login'] = user.login
        session['role'] = user.role
        return redirect(url_for('catalog'))

    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'GET':
        return render_template('register.html')

    login_value = request.form['login'].strip()
    password = request.form['password']
    name = request.form['name'].strip()
    phone = request.form['phone'].strip()
    email = request.form['email'].strip()

    if len(password) < 6:
        flash('Пароль должен быть не короче 6 символов', 'warning')
        return render_template('register.html')
    if any('а' <= c <= 'я' or 'А' <= c <= 'Я' or c in 'ёЁ' for c in password):
        flash('В пароле не может быть русских букв', 'warning')
        return render_template('register.html')

    if phone == '':
        phone = None

    password_hash = generate_password_hash(password)

    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute(
            "CALL p_register_GulunovTG_A_07_24(%s, %s, %s, %s, %s, %s)",
            (login_value, password_hash, name, phone, email, None)
        )
        new_id = cur.fetchone()['p_new_id']
        conn.commit()                     # зафиксировать нового пользователя
    except psycopg2.errors.UniqueViolation:
        conn.rollback()
        flash('Такой логин или email уже занят', 'danger')
        return render_template('register.html')
    except psycopg2.errors.CheckViolation:
        conn.rollback()
        flash('Номер телефона должен содержать 11 цифр', 'danger')
        return render_template('register.html')
    except psycopg2.Error as e:
        conn.rollback()
        flash('Ошибка базы: ' + (e.pgerror or str(e)).strip(), 'danger')
        return render_template('register.html')
    finally:
        cur.close()
        conn.close()

    session['user_id'] = new_id
    session['login'] = login_value.lower()
    session['role'] = 'customer'
    return redirect(url_for('catalog'))


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'GET':
        user = User.query.get(session['user_id'])
        return render_template('profile.html', user=user)

    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute('CALL p_update_user_GulunovTG_A_07_24(%s, %s, %s, %s)',
                    (session['user_id'], request.form['name'],
                     request.form['phone'], request.form['email']))
        conn.commit()
        flash('Профиль обновлён', 'success')
    except psycopg2.Error as e:
        conn.rollback()
        flash(e.diag.message_primary or str(e), 'danger')
    finally:
        cur.close()
        conn.close()

    return redirect(url_for('profile'))