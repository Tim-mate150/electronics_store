import psycopg2
from flask import render_template, request, redirect, url_for, session, flash
from db import connect_db
from app import app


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
