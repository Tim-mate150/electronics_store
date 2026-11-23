import psycopg2
from flask import render_template, request, redirect, url_for, session, flash
from db import db, connect_db
from models import Supplier
from app import app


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
