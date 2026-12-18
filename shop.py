import psycopg2
from flask import render_template, request, redirect, url_for, session, flash
from db import connect_db
from app import app

CATALOG_VIEW = {
    'customer': 'v_catalog_customer_GulunovTG_A_07_24',
    'manager':  'v_catalog_staff_GulunovTG_A_07_24',
    'admin':    'v_catalog_staff_GulunovTG_A_07_24',
}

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


@app.route('/')
def catalog():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    view = CATALOG_VIEW[session['role']]
    category = request.args.get('category', '')
    price_from = request.args.get('price_from', '')
    price_to = request.args.get('price_to', '')

    try:
        if price_from:
            float(price_from)
        if price_to:
            float(price_to)
    except ValueError:
        flash('Цена должна быть числом', 'warning')
        price_from = ''
        price_to = ''

    conditions = []
    params = []

    if category:
        conditions.append('category = %s')
        params.append(category)
    if price_from:
        conditions.append('price >= %s')
        params.append(price_from)
    if price_to:
        conditions.append('price <= %s')
        params.append(price_to)

    where = ''
    if conditions:
        where = ' WHERE ' + ' AND '.join(conditions)

    conn = connect_db()
    cur = conn.cursor()

    cur.execute(f'SELECT DISTINCT category FROM {view} ORDER BY category')
    categories = cur.fetchall()

    cur.execute(f'SELECT * FROM {view}{where} ORDER BY category, product_name', params)
    products = cur.fetchall()

    cur.close()
    conn.close()

    return render_template('catalog.html', products=products, categories=categories,
                           category=category, price_from=price_from, price_to=price_to,
                           is_staff=session['role'] in ('manager', 'admin'))