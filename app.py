from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import check_password_hash

import config
from db import db, connect_db
from models import User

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


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


@app.route('/')
def catalog():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    # имя представления берётся из словаря, а не из запроса — подменить нельзя
    view = CATALOG_VIEW[session['role']]

    conn = connect_db()  # подключиться
    cur = conn.cursor()  # создать курсор
    cur.execute(f'SELECT * FROM {view} ORDER BY category, product_name')
    products = cur.fetchall()  # получить результат
    cur.close()  # закрыть курсор
    conn.close()  # закрыть соединение

    return render_template('catalog.html', products=products,
                           is_staff=session['role'] in ('manager', 'admin'))


if __name__ == '__main__':
    app.run(debug=True)