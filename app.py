from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import check_password_hash

import config
from db import db, connect_db
from models import User

import psycopg2
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.config['SECRET_KEY'] = config.SECRET_KEY
app.config['SQLALCHEMY_DATABASE_URI'] = config.SQLALCHEMY_DATABASE_URI
db.init_app(app)

# Какой каталог показывать какой роли (пункт 8: разные VIEW для разных ролей)
CATALOG_VIEW = {
    'customer': 'v_catalog_customer_GulunovTG_A_07_24',
    'manager':  'v_catalog_staff_GulunovTG_A_07_24',
    'admin':    'v_catalog_staff_GulunovTG_A_07_24',
}


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        login_value = request.form['login'].strip().lower()
        password = request.form['password']

        # ORM: SELECT ... WHERE login = ... AND is_deleted = false LIMIT 1
        user = User.query.filter_by(login=login_value, is_deleted=False).first()

        if user is None or not check_password_hash(user.password_hash, password):
            flash('Неверный логин или пароль')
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
        flash('Пароль должен быть не короче 6 символов')
        return render_template('register.html')
    s = set("абвгдеёжзийклмнопрстуфхцчшщъыьэюяАБВГДEЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ")
    if any(char in s for char in password):
        flash("В пароле не может быть русских букв")
        return render_template('register.html')

    if phone == '':
        phone = None                      # пустое поле -> NULL, а не пустая строка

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
        flash('Такой логин или email уже занят')
        return render_template('register.html')
    except psycopg2.errors.CheckViolation:
        conn.rollback()
        flash('Номер телефона должен содержать 11 цифр')
        return render_template('register.html')
    except psycopg2.Error as e:
        conn.rollback()
        flash('Ошибка базы: ' + (e.pgerror or str(e)).strip())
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


@app.route('/')
def catalog():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    view = CATALOG_VIEW[session['role']]    # имя из словаря, не из запроса
    category = request.args.get('category', '')

    conn = connect_db()
    cur = conn.cursor()

    cur.execute(f'SELECT DISTINCT category FROM {view} ORDER BY category')
    categories = cur.fetchall()

    if category:
        cur.execute(f'SELECT * FROM {view} WHERE category = %s ORDER BY product_name',
                    (category,))
    else:
        cur.execute(f'SELECT * FROM {view} ORDER BY category, product_name')
    products = cur.fetchall()

    cur.close()
    conn.close()

    return render_template('catalog.html', products=products, categories=categories,
                           category=category,
                           is_staff=session['role'] in ('manager', 'admin'))


if __name__ == '__main__':
    app.run(debug=True)