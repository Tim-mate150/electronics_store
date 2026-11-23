import psycopg2
from flask import render_template, request, redirect, url_for, session, flash
from db import connect_db
from models import Supplier
from app import app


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
