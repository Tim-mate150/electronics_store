from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import check_password_hash

import config
from db import db, connect_db
from models import User, Supplier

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


@app.route('/cart')
def cart():
    if session.get('role') != 'customer':
        return redirect(url_for('login'))

    stored = session.get('cart', {})
    lines = []
    total = 0

    if stored:
        ids = [int(k) for k in stored]

        conn = connect_db()
        cur = conn.cursor()
        cur.execute(
            'SELECT * FROM v_catalog_customer_GulunovTG_A_07_24 '
            'WHERE product_id = ANY(%s)', (ids,))
        products = cur.fetchall()
        cur.close()
        conn.close()

        for p in products:
            qty = stored[str(p['product_id'])]
            line_total = p['price'] * qty
            total = total + line_total
            lines.append({'product': p, 'qty': qty, 'line_total': line_total})

    return render_template('cart.html', lines=lines, total=total)


@app.route('/cart/add', methods=['POST'])
def cart_add():
    if session.get('role') != 'customer':
        return redirect(url_for('login'))

    product_id = request.form['product_id']

    conn = connect_db()
    cur = conn.cursor()
    cur.execute(
        'SELECT product_name, in_stock FROM v_catalog_customer_GulunovTG_A_07_24 '
        'WHERE product_id = %s', (int(product_id),))
    product = cur.fetchone()
    cur.close()
    conn.close()

    if product is None:
        flash('Товар недоступен', 'warning')
        return redirect(url_for('catalog'))

    cart = session.get('cart', {})
    qty = cart.get(product_id, 0)

    if qty + 1 > product['in_stock']:
        flash('На складе только ' + str(product['in_stock']) + ' шт.', 'warning')
        return redirect(url_for('catalog'))

    cart[product_id] = qty + 1
    session['cart'] = cart
    session.modified = True

    if request.form.get('back') == 'cart':
        return redirect(url_for('cart'))
    return redirect(url_for('catalog'))


@app.route('/cart/remove', methods=['POST'])
def cart_remove():
    if session.get('role') != 'customer':
        return redirect(url_for('login'))

    product_id = request.form['product_id']
    cart = session.get('cart', {})
    qty = cart.get(product_id, 0)

    if qty <= 1:
        cart.pop(product_id, None)
    else:
        cart[product_id] = qty - 1

    session['cart'] = cart
    session.modified = True

    if request.form.get('back') == 'cart':
        return redirect(url_for('cart'))
    return redirect(url_for('catalog'))


@app.route('/checkout', methods=['POST'])
def checkout():
    if session.get('role') != 'customer':
        return redirect(url_for('login'))

    stored = session.get('cart', {})
    address = request.form['address'].strip()

    if not stored:
        flash('Корзина пуста', 'warning')
        return redirect(url_for('cart'))

    if address == '':
        flash('Укажите адрес доставки', 'warning')
        return redirect(url_for('cart'))

    # оформление заказа - это одна транзакция
    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute('CALL p_create_order_GulunovTG_A_07_24(%s, %s, %s)',
                    (session['user_id'], address, None))
        order_id = cur.fetchone()['p_new_id']

        for product_id, qty in stored.items():
            cur.execute('CALL p_add_order_item_GulunovTG_A_07_24(%s, %s, %s)',
                        (order_id, int(product_id), qty))

        conn.commit()
    except psycopg2.Error as e:
        conn.rollback()
        flash(e.diag.message_primary or str(e), 'danger')
        return redirect(url_for('cart'))
    finally:
        cur.close()
        conn.close()

    session['cart'] = {}
    session.modified = True
    flash('Заказ №' + str(order_id) + ' создан', 'success')
    return redirect(url_for('orders'))


@app.route('/orders')
def orders():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = connect_db()
    cur = conn.cursor()

    if session['role'] == 'customer':
        cur.execute('SELECT * FROM v_orders_customer_GulunovTG_A_07_24 '
                    'WHERE customer_id = %s ORDER BY created_at DESC',
                    (session['user_id'],))
    elif session['role'] == 'manager':
        cur.execute('SELECT * FROM v_orders_manager_GulunovTG_A_07_24 '
                    'ORDER BY created_at DESC')
    else:
        cur.execute('SELECT * FROM v_orders_admin_GulunovTG_A_07_24 '
                    'ORDER BY created_at DESC')

    rows = cur.fetchall()
    cur.close()
    conn.close()

    return render_template('orders.html', orders=rows)


@app.route('/order/<int:order_id>')
def order_detail(order_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = connect_db()
    cur = conn.cursor()

    if session['role'] == 'customer':
        cur.execute('SELECT * FROM v_orders_customer_GulunovTG_A_07_24 '
                    'WHERE order_id = %s AND customer_id = %s',
                    (order_id, session['user_id']))
    elif session['role'] == 'manager':
        cur.execute('SELECT * FROM v_orders_manager_GulunovTG_A_07_24 '
                    'WHERE order_id = %s', (order_id,))
    else:
        cur.execute('SELECT * FROM v_orders_admin_GulunovTG_A_07_24 '
                    'WHERE order_id = %s', (order_id,))

    order = cur.fetchone()

    if order is None:
        cur.close()
        conn.close()
        flash('Заказ не найден или недоступен', 'danger')
        return redirect(url_for('orders'))

    cur.execute('SELECT * FROM v_order_items_GulunovTG_A_07_24 '
                'WHERE order_id = %s ORDER BY product_name', (order_id,))
    items = cur.fetchall()

    cur.close()
    conn.close()

    return render_template('order.html', order=order, items=items)


@app.route('/order/<int:order_id>/pay', methods=['POST'])
def order_pay(order_id):
    if session.get('role') != 'customer':
        return redirect(url_for('login'))

    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute('SELECT order_id FROM v_orders_customer_GulunovTG_A_07_24 '
                    'WHERE order_id = %s AND customer_id = %s',
                    (order_id, session['user_id']))
        if cur.fetchone() is None:
            flash('Заказ недоступен', 'danger')
            return redirect(url_for('orders'))

        cur.execute('CALL p_pay_order_GulunovTG_A_07_24(%s, %s)',
                    (order_id, request.form['payment_method']))
        conn.commit()
        flash('Заказ оплачен, товары списаны со склада', 'success')
    except psycopg2.Error as e:
        conn.rollback()
        flash(e.diag.message_primary or str(e), 'danger')
    finally:
        cur.close()
        conn.close()

    return redirect(url_for('order_detail', order_id=order_id))


@app.route('/order/<int:order_id>/deliver', methods=['POST'])
def order_deliver(order_id):
    if session.get('role') not in ('manager', 'admin'):
        return redirect(url_for('login'))

    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute('CALL p_deliver_order_GulunovTG_A_07_24(%s)', (order_id,))
        conn.commit()
        flash('Заказ отмечен как доставленный', 'success')
    except psycopg2.Error as e:
        conn.rollback()
        flash(e.diag.message_primary or str(e), 'danger')
    finally:
        cur.close()
        conn.close()

    return redirect(url_for('order_detail', order_id=order_id))


@app.route('/order/<int:order_id>/cancel', methods=['POST'])
def order_cancel(order_id):
    if session.get('role') not in ('customer', 'admin'):
        return redirect(url_for('login'))

    conn = connect_db()
    cur = conn.cursor()
    try:
        if session['role'] == 'customer':
            cur.execute('SELECT order_id FROM v_orders_customer_GulunovTG_A_07_24 '
                        'WHERE order_id = %s AND customer_id = %s',
                        (order_id, session['user_id']))
            if cur.fetchone() is None:
                flash('Заказ недоступен', 'danger')
                return redirect(url_for('orders'))

        cur.execute('CALL p_cancel_order_GulunovTG_A_07_24(%s)', (order_id,))
        conn.commit()
        flash('Заказ отменён. Оплаченные товары возвращены на склад', 'success')
    except psycopg2.Error as e:
        conn.rollback()
        flash(e.diag.message_primary or str(e), 'danger')
    finally:
        cur.close()
        conn.close()

    return redirect(url_for('order_detail', order_id=order_id))


@app.route('/order/<int:order_id>/delete', methods=['POST'])
def order_delete(order_id):
    if session.get('role') not in ('customer', 'admin'):
        return redirect(url_for('login'))

    conn = connect_db()
    cur = conn.cursor()
    try:
        if session['role'] == 'customer':
            cur.execute('SELECT order_id FROM v_orders_customer_GulunovTG_A_07_24 '
                        'WHERE order_id = %s AND customer_id = %s',
                        (order_id, session['user_id']))
            if cur.fetchone() is None:
                flash('Заказ недоступен', 'danger')
                return redirect(url_for('orders'))

        cur.execute('CALL p_delete_order_GulunovTG_A_07_24(%s)', (order_id,))
        conn.commit()
        flash('Черновик удалён вместе с позициями', 'success')
    except psycopg2.Error as e:
        conn.rollback()
        flash(e.diag.message_primary or str(e), 'danger')
    finally:
        cur.close()
        conn.close()

    return redirect(url_for('orders'))


@app.route('/manage/suppliers')
def manage_suppliers():
    if session.get('role') not in ('manager', 'admin'):
        flash('Недостаточно прав', 'warning')
        return redirect(url_for('catalog'))

    suppliers = Supplier.query.order_by(Supplier.name).all()
    return render_template('manage_suppliers.html', suppliers=suppliers)


@app.route('/manage/supplier/new', methods=['GET', 'POST'])
def supplier_new():
    if session.get('role') not in ('manager', 'admin'):
        return redirect(url_for('login'))

    if request.method == 'GET':
        return render_template('supplier_form.html', supplier=None)

    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute('CALL p_add_supplier_gulunovtg_a_07_24(%s,%s,%s,%s,%s)',
                    (request.form['supplier_name'], request.form['phone'],
                     request.form['address'], request.form['supplier_type'], None))
        new_id = cur.fetchone()['p_new_id']
        conn.commit()
        flash('Поставщик №' + str(new_id) + ' добавлен', 'success')
    except psycopg2.Error as e:
        conn.rollback()
        flash(e.diag.message_primary or str(e), 'danger')
    finally:
        cur.close()
        conn.close()

    return redirect(url_for('manage_suppliers'))


@app.route('/manage/supplier/<int:supplier_id>/edit', methods=['GET', 'POST'])
def supplier_edit(supplier_id):
    if session.get('role') not in ('manager', 'admin'):
        return redirect(url_for('login'))

    if request.method == 'GET':
        supplier = Supplier.query.get(supplier_id)
        if supplier is None:
            flash('Поставщик не найден', 'danger')
            return redirect(url_for('manage_suppliers'))
        return render_template('supplier_form.html', supplier=supplier)

    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute('CALL p_update_supplier_gulunovtg_a_07_24(%s,%s,%s,%s,%s)',
                    (supplier_id, request.form['supplier_name'], request.form['phone'],
                     request.form['address'], request.form['supplier_type']))
        conn.commit()
        flash('Поставщик изменён', 'success')
    except psycopg2.Error as e:
        conn.rollback()
        flash(e.diag.message_primary or str(e), 'danger')
    finally:
        cur.close()
        conn.close()

    return redirect(url_for('manage_suppliers'))


@app.route('/manage/supplier/<int:supplier_id>/delete', methods=['POST'])
def supplier_delete(supplier_id):
    if session.get('role') not in ('manager', 'admin'):
        return redirect(url_for('login'))

    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute('CALL p_delete_supplier_gulunovtg_a_07_24(%s)', (supplier_id,))
        conn.commit()
        flash('Поставщик удалён или перемещён в архив', 'success')
    except psycopg2.Error as e:
        conn.rollback()
        flash(e.diag.message_primary or str(e), 'danger')
    finally:
        cur.close()
        conn.close()

    return redirect(url_for('manage_suppliers'))


@app.route('/manage/products')
def manage_products():
    if session.get('role') not in ('manager', 'admin'):
        return redirect(url_for('login'))

    conn = connect_db()
    cur = conn.cursor()
    cur.execute('SELECT * FROM v_catalog_staff_GulunovTG_A_07_24 '
                'ORDER BY category, product_name')
    products = cur.fetchall()
    cur.close()
    conn.close()

    return render_template('manage_products.html', products=products)


@app.route('/manage/product/new', methods=['GET', 'POST'])
def product_new():
    if session.get('role') not in ('manager', 'admin'):
        return redirect(url_for('login'))

    if request.method == 'GET':
        suppliers = Supplier.query.filter_by(is_archived=False).order_by(Supplier.name).all()
        return render_template('product_form.html', product=None, suppliers=suppliers)

    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute('CALL p_add_product_GulunovTG_A_07_24(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)',
                    (request.form['product_name'], request.form['model'],
                     request.form['manufacturer'], request.form['price'],
                     request.form['in_stock'], request.form['warranty_months'],
                     request.form['category'], request.form['supplier_id'],
                     session['user_id'], None))
        new_id = cur.fetchone()['p_new_id']
        conn.commit()
        flash('Товар №' + str(new_id) + ' добавлен', 'success')
    except psycopg2.Error as e:
        conn.rollback()
        flash(e.diag.message_primary or str(e), 'danger')
    finally:
        cur.close()
        conn.close()

    return redirect(url_for('manage_products'))


@app.route('/manage/product/<int:product_id>/edit', methods=['GET', 'POST'])
def product_edit(product_id):
    if session.get('role') not in ('manager', 'admin'):
        return redirect(url_for('login'))

    if request.method == 'GET':
        conn = connect_db()
        cur = conn.cursor()
        cur.execute('SELECT * FROM v_catalog_staff_GulunovTG_A_07_24 WHERE product_id = %s',
                    (product_id,))
        product = cur.fetchone()
        cur.close()
        conn.close()

        if product is None:
            flash('Товар не найден', 'danger')
            return redirect(url_for('manage_products'))

        suppliers = Supplier.query.filter_by(is_archived=False).order_by(Supplier.name).all()
        return render_template('product_form.html', product=product, suppliers=suppliers)

    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute('CALL p_update_product_GulunovTG_A_07_24(%s,%s,%s,%s,%s,%s,%s,%s)',
                    (product_id, request.form['product_name'], request.form['model'],
                     request.form['manufacturer'], request.form['price'],
                     request.form['warranty_months'], request.form['category'],
                     request.form['supplier_id']))
        conn.commit()
        flash('Товар изменён', 'success')
    except psycopg2.Error as e:
        conn.rollback()
        flash(e.diag.message_primary or str(e), 'danger')
    finally:
        cur.close()
        conn.close()

    return redirect(url_for('manage_products'))


@app.route('/manage/product/<int:product_id>/restock', methods=['POST'])
def product_restock(product_id):
    if session.get('role') not in ('manager', 'admin'):
        return redirect(url_for('login'))

    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute('CALL p_restock_GulunovTG_A_07_24(%s, %s)',
                    (product_id, request.form['qty']))
        conn.commit()
        flash('Приход оформлен', 'success')
    except psycopg2.Error as e:
        conn.rollback()
        flash(e.diag.message_primary or str(e), 'danger')
    finally:
        cur.close()
        conn.close()

    return redirect(url_for('manage_products'))


@app.route('/manage/product/<int:product_id>/delete', methods=['POST'])
def product_delete(product_id):
    if session.get('role') not in ('manager', 'admin'):
        return redirect(url_for('login'))

    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute('CALL p_delete_product_GulunovTG_A_07_24(%s)', (product_id,))
        conn.commit()
        flash('Товар удалён или перемещён в архив', 'success')
    except psycopg2.Error as e:
        conn.rollback()
        flash(e.diag.message_primary or str(e), 'danger')
    finally:
        cur.close()
        conn.close()

    return redirect(url_for('manage_products'))


@app.route('/manage/product/<int:product_id>/restore', methods=['POST'])
def product_restore(product_id):
    if session.get('role') not in ('manager', 'admin'):
        return redirect(url_for('login'))

    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute('CALL p_restore_product_GulunovTG_A_07_24(%s)', (product_id,))
        conn.commit()
        flash('Товар возвращён в каталог', 'success')
    except psycopg2.Error as e:
        conn.rollback()
        flash(e.diag.message_primary or str(e), 'danger')
    finally:
        cur.close()
        conn.close()

    return redirect(url_for('manage_products'))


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