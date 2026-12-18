-- ХРАНИМЫЕ ПРОЦЕДУРЫ --

CREATE OR REPLACE PROCEDURE p_register_GulunovTG_A_07_24(
    p_login VARCHAR, p_hash VARCHAR, p_name VARCHAR,
    p_phone VARCHAR, p_email VARCHAR,
    INOUT p_new_id INTEGER DEFAULT NULL)
LANGUAGE plpgsql AS $$
BEGIN
    INSERT INTO users_GulunovTG_A_07_24
        (login_GulunovTG_A_07_24, password_hash_GulunovTG_A_07_24,
         user_name_GulunovTG_A_07_24, user_phone_GulunovTG_A_07_24,
         user_email_GulunovTG_A_07_24, user_role_GulunovTG_A_07_24)
    VALUES (p_login, p_hash, p_name, p_phone,
            p_email, 'customer')
    RETURNING user_id_GulunovTG_A_07_24 INTO p_new_id;
END;
$$;


CREATE OR REPLACE PROCEDURE p_update_user_GulunovTG_A_07_24(
    p_user_id INTEGER, p_name VARCHAR, p_phone VARCHAR, p_email VARCHAR)
LANGUAGE plpgsql AS $$
BEGIN
    UPDATE users_GulunovTG_A_07_24
    SET user_name_GulunovTG_A_07_24  = p_name,
        user_phone_GulunovTG_A_07_24 = p_phone,
        user_email_GulunovTG_A_07_24 = p_email
    WHERE user_id_GulunovTG_A_07_24 = p_user_id;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Пользователь % не найден', p_user_id;
    END IF;
END;
$$;


CREATE OR REPLACE PROCEDURE p_set_user_role_GulunovTG_A_07_24(
    p_user_id INTEGER, p_role VARCHAR)
LANGUAGE plpgsql AS $$
DECLARE
    v_role  VARCHAR(10);
    v_login VARCHAR(50);
BEGIN
    SELECT user_role_GulunovTG_A_07_24, login_GulunovTG_A_07_24
      INTO v_role, v_login
    FROM users_GulunovTG_A_07_24
    WHERE user_id_GulunovTG_A_07_24 = p_user_id;

    IF v_role IS NULL THEN
        RAISE EXCEPTION 'Пользователь % не найден', p_user_id;
    END IF;

    IF v_role = 'admin' THEN
        RAISE EXCEPTION 'Роль администратора % изменить нельзя', v_login;
    END IF;

    UPDATE users_GulunovTG_A_07_24
    SET user_role_GulunovTG_A_07_24 = p_role
    WHERE user_id_GulunovTG_A_07_24 = p_user_id;
END;
$$;


CREATE OR REPLACE PROCEDURE p_delete_user_GulunovTG_A_07_24(p_user_id INTEGER)
LANGUAGE plpgsql AS $$
BEGIN
    IF EXISTS (SELECT 1 FROM orders_GulunovTG_A_07_24
                WHERE customer_id_GulunovTG_A_07_24 = p_user_id)
       OR EXISTS (SELECT 1 FROM products_GulunovTG_A_07_24
                   WHERE employee_id_GulunovTG_A_07_24 = p_user_id) THEN
        UPDATE users_GulunovTG_A_07_24
        SET is_deleted_GulunovTG_A_07_24 = TRUE
        WHERE user_id_GulunovTG_A_07_24 = p_user_id;
        RAISE NOTICE 'Пользователь участвует в истории операций и перемещён в архив';
    ELSE
        DELETE FROM users_GulunovTG_A_07_24
        WHERE user_id_GulunovTG_A_07_24 = p_user_id;
    END IF;
END;
$$;


CREATE OR REPLACE PROCEDURE p_add_supplier_GulunovTG_A_07_24(
    p_name VARCHAR, p_phone VARCHAR, p_address VARCHAR, p_type VARCHAR,
    INOUT p_new_id INTEGER DEFAULT NULL)
LANGUAGE plpgsql AS $$
BEGIN
    INSERT INTO suppliers_GulunovTG_A_07_24
        (supplier_name_GulunovTG_A_07_24, supplier_phone_GulunovTG_A_07_24,
         supplier_address_GulunovTG_A_07_24, supplier_type_GulunovTG_A_07_24)
    VALUES (p_name, p_phone, p_address, p_type)
    RETURNING supplier_id_GulunovTG_A_07_24 INTO p_new_id;
END;
$$;


CREATE OR REPLACE PROCEDURE p_update_supplier_GulunovTG_A_07_24(
    p_supplier_id INTEGER, p_name VARCHAR, p_phone VARCHAR,
    p_address VARCHAR, p_type VARCHAR)
LANGUAGE plpgsql AS $$
BEGIN
    UPDATE suppliers_GulunovTG_A_07_24
    SET supplier_name_GulunovTG_A_07_24 = p_name,
        supplier_phone_GulunovTG_A_07_24 = p_phone,
        supplier_address_GulunovTG_A_07_24 = p_address,
        supplier_type_GulunovTG_A_07_24 = p_type
    WHERE supplier_id_GulunovTG_A_07_24 = p_supplier_id;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Поставщик % не найден', p_supplier_id;
    END IF;
END;
$$;


CREATE OR REPLACE PROCEDURE p_delete_supplier_GulunovTG_A_07_24(p_supplier_id INTEGER)
LANGUAGE plpgsql AS $$
BEGIN
    IF EXISTS (SELECT 1 FROM products_GulunovTG_A_07_24
               WHERE supplier_id_GulunovTG_A_07_24 = p_supplier_id) THEN
        UPDATE suppliers_GulunovTG_A_07_24
        SET is_deleted_GulunovTG_A_07_24 = TRUE
        WHERE supplier_id_GulunovTG_A_07_24 = p_supplier_id;
        RAISE NOTICE 'У поставщика есть товары, он перемещён в архив';
    ELSE
        DELETE FROM suppliers_GulunovTG_A_07_24
         WHERE supplier_id_GulunovTG_A_07_24 = p_supplier_id;
    END IF;
END;
$$;


CREATE OR REPLACE PROCEDURE p_add_product_GulunovTG_A_07_24(
    p_name VARCHAR, p_model VARCHAR, p_manufacturer VARCHAR,
    p_price NUMERIC, p_stock INTEGER, p_warranty INTEGER,
    p_category VARCHAR, p_supplier_id INTEGER, p_created_by INTEGER,
    INOUT p_new_id INTEGER DEFAULT NULL)
LANGUAGE plpgsql AS $$
DECLARE
    v_role VARCHAR(10);
BEGIN
    SELECT user_role_GulunovTG_A_07_24 INTO v_role
    FROM users_GulunovTG_A_07_24
    WHERE user_id_GulunovTG_A_07_24 = p_created_by;

    IF v_role IS NULL OR v_role NOT IN ('manager','admin') THEN
        RAISE EXCEPTION 'Карточку товара может создать только сотрудник';
    END IF;

    INSERT INTO products_GulunovTG_A_07_24
        (product_name_GulunovTG_A_07_24, product_model_GulunovTG_A_07_24,
         manufacturer_GulunovTG_A_07_24, price_GulunovTG_A_07_24,
         quantity_in_stock_GulunovTG_A_07_24, warranty_months_GulunovTG_A_07_24,
         category_GulunovTG_A_07_24, supplier_id_GulunovTG_A_07_24,
         employee_id_GulunovTG_A_07_24)
    VALUES (p_name, p_mode, p_manufacturer, p_price, p_stock, p_warranty,
	        p_category, p_supplier_id, p_created_by)
    RETURNING product_id_GulunovTG_A_07_24 INTO p_new_id;
END;
$$;


CREATE OR REPLACE PROCEDURE p_update_product_GulunovTG_A_07_24(
    p_product_id INTEGER, p_name VARCHAR, p_model VARCHAR, p_manufacturer VARCHAR,
    p_price NUMERIC, p_warranty INTEGER, p_category VARCHAR, p_supplier_id INTEGER)
LANGUAGE plpgsql AS $$
BEGIN
    UPDATE products_GulunovTG_A_07_24
    SET product_name_GulunovTG_A_07_24 = p_name,
        product_model_GulunovTG_A_07_24 = p_model,
        manufacturer_GulunovTG_A_07_24 = p_manufacturer,
        price_GulunovTG_A_07_24 = p_price,
        warranty_months_GulunovTG_A_07_24 = p_warranty,
        category_GulunovTG_A_07_24 = p_category,
        supplier_id_GulunovTG_A_07_24 = p_supplier_id
    WHERE product_id_GulunovTG_A_07_24 = p_product_id;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Товар % не найден', p_product_id;
    END IF;
END;
$$;


CREATE OR REPLACE PROCEDURE p_restock_GulunovTG_A_07_24(
    p_product_id INTEGER, p_qty INTEGER)
LANGUAGE plpgsql AS $$
BEGIN
    IF p_qty <= 0 THEN
        RAISE EXCEPTION 'Количество прихода должно быть больше нуля';
    END IF;

    UPDATE products_GulunovTG_A_07_24
    SET quantity_in_stock_GulunovTG_A_07_24 = quantity_in_stock_GulunovTG_A_07_24 + p_qty
    WHERE product_id_GulunovTG_A_07_24 = p_product_id;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Товар % не найден', p_product_id;
    END IF;
END;
$$;


CREATE OR REPLACE PROCEDURE p_delete_product_GulunovTG_A_07_24(p_product_id INTEGER)
LANGUAGE plpgsql AS $$
BEGIN
    IF EXISTS (SELECT 1 FROM order_items_GulunovTG_A_07_24
                WHERE product_id_GulunovTG_A_07_24 = p_product_id) THEN
        UPDATE products_GulunovTG_A_07_24
        SET is_deleted_GulunovTG_A_07_24 = TRUE
        WHERE product_id_GulunovTG_A_07_24 = p_product_id;
        RAISE NOTICE 'Товар участвует в продажах и перемещён в архив';
    ELSE
        DELETE FROM products_GulunovTG_A_07_24
        WHERE product_id_GulunovTG_A_07_24 = p_product_id;
    END IF;
END;
$$;


CREATE OR REPLACE PROCEDURE p_restore_product_GulunovTG_A_07_24(p_product_id INTEGER)
LANGUAGE plpgsql AS $$
BEGIN
    UPDATE products_GulunovTG_A_07_24
    SET is_deleted_GulunovTG_A_07_24 = FALSE
    WHERE product_id_GulunovTG_A_07_24 = p_product_id;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Товар % не найден', p_product_id;
    END IF;
END;
$$;


CREATE OR REPLACE PROCEDURE p_create_order_GulunovTG_A_07_24(
    p_customer_id INTEGER, p_address VARCHAR,
    INOUT p_new_id INTEGER DEFAULT NULL)
LANGUAGE plpgsql AS $$
BEGIN
    INSERT INTO orders_GulunovTG_A_07_24
        (customer_id_GulunovTG_A_07_24, status_GulunovTG_A_07_24,
         delivery_address_GulunovTG_A_07_24)
    VALUES (p_customer_id, 'new', trim(p_address))
    RETURNING order_id_GulunovTG_A_07_24 INTO p_new_id;
END;
$$;


CREATE OR REPLACE PROCEDURE p_add_order_item_GulunovTG_A_07_24(
    p_order_id INTEGER, p_product_id INTEGER, p_qty INTEGER)
LANGUAGE plpgsql AS $$
BEGIN
    INSERT INTO order_items_GulunovTG_A_07_24
        (order_id_GulunovTG_A_07_24, product_id_GulunovTG_A_07_24,
         quantity_items_GulunovTG_A_07_24, price_at_sale_GulunovTG_A_07_24)
    VALUES (p_order_id, p_product_id, p_qty, NULL);
END;
$$;


CREATE OR REPLACE PROCEDURE p_pay_order_GulunovTG_A_07_24(
    p_order_id INTEGER, p_payment_method VARCHAR)
LANGUAGE plpgsql AS $$
DECLARE
    v_status VARCHAR(15);
BEGIN
    SELECT status_GulunovTG_A_07_24 INTO v_status
    FROM orders_GulunovTG_A_07_24
    WHERE order_id_GulunovTG_A_07_24 = p_order_id;
    IF v_status IS NULL OR v_status <> 'new' THEN
        RAISE EXCEPTION 'Заказ не найден или уже оплачен';
    END IF;

    IF NOT EXISTS (SELECT 1 FROM order_items_GulunovTG_A_07_24
                   WHERE order_id_GulunovTG_A_07_24 = p_order_id) THEN
        RAISE EXCEPTION 'Нельзя оплатить пустой заказ';
    END IF;

    IF EXISTS (
        SELECT 1 FROM order_items_GulunovTG_A_07_24 i
        JOIN products_GulunovTG_A_07_24 p
		  ON p.product_id_GulunovTG_A_07_24 = i.product_id_GulunovTG_A_07_24
        WHERE i.order_id_GulunovTG_A_07_24 = p_order_id
          AND p.quantity_in_stock_GulunovTG_A_07_24 < i.quantity_items_GulunovTG_A_07_24) THEN
        RAISE EXCEPTION 'Недостаточно товара на складе';
    END IF;

    UPDATE orders_GulunovTG_A_07_24
    SET status_GulunovTG_A_07_24 = 'paid',
        paid_at_GulunovTG_A_07_24 = now(),
        payment_method_GulunovTG_A_07_24 = p_payment_method,
        receipt_number_GulunovTG_A_07_24 = 'R-' || lpad(p_order_id::text, 6, '0')
    WHERE order_id_GulunovTG_A_07_24 = p_order_id;
END;
$$;


CREATE OR REPLACE PROCEDURE p_delete_order_GulunovTG_A_07_24(p_order_id INTEGER)
LANGUAGE plpgsql AS $$
DECLARE
    v_status VARCHAR(15);
BEGIN
    SELECT status_GulunovTG_A_07_24 INTO v_status
    FROM orders_GulunovTG_A_07_24
    WHERE order_id_GulunovTG_A_07_24 = p_order_id;
    IF v_status IS NULL THEN
        RAISE EXCEPTION 'Заказ % не найден', p_order_id;
    END IF;
    IF v_status <> 'new' THEN
        RAISE EXCEPTION 'Удалить можно только неоплаченный заказ';
    END IF;

    DELETE FROM orders_GulunovTG_A_07_24
    WHERE order_id_GulunovTG_A_07_24 = p_order_id;
END;
$$;


CREATE OR REPLACE PROCEDURE p_deliver_order_GulunovTG_A_07_24(p_order_id INTEGER)
LANGUAGE plpgsql AS $$
DECLARE
    v_status VARCHAR(15);
BEGIN
    SELECT status_GulunovTG_A_07_24 INTO v_status
    FROM orders_GulunovTG_A_07_24
    WHERE order_id_GulunovTG_A_07_24 = p_order_id;

    IF v_status IS NULL THEN
        RAISE EXCEPTION 'Заказ % не найден', p_order_id;
    END IF;
    IF v_status <> 'paid' THEN
        RAISE EXCEPTION 'Доставить можно только оплаченный заказ';
    END IF;

    UPDATE orders_GulunovTG_A_07_24
    SET status_GulunovTG_A_07_24 = 'delivered'
    WHERE order_id_GulunovTG_A_07_24 = p_order_id;
END;
$$;


CREATE OR REPLACE PROCEDURE p_cancel_order_GulunovTG_A_07_24(p_order_id INTEGER)
LANGUAGE plpgsql AS $$
DECLARE
    v_status VARCHAR(15);
BEGIN
    SELECT status_GulunovTG_A_07_24 INTO v_status
    FROM orders_GulunovTG_A_07_24
    WHERE order_id_GulunovTG_A_07_24 = p_order_id;
    IF v_status IS NULL THEN
        RAISE EXCEPTION 'Заказ % не найден', p_order_id;
    END IF;

    IF v_status IN ('cancelled','delivered') THEN
        RAISE EXCEPTION 'Заказ в статусе % отменить нельзя', v_status;
    END IF;

    IF v_status = 'paid' THEN
        UPDATE products_GulunovTG_A_07_24 p
        SET quantity_in_stock_GulunovTG_A_07_24 =
            p.quantity_in_stock_GulunovTG_A_07_24 + i.quantity_items_GulunovTG_A_07_24
        FROM order_items_GulunovTG_A_07_24 i
        WHERE i.order_id_GulunovTG_A_07_24 = p_order_id
          AND i.product_id_GulunovTG_A_07_24 = p.product_id_GulunovTG_A_07_24;
    END IF;

    UPDATE orders_GulunovTG_A_07_24
    SET status_GulunovTG_A_07_24 = 'cancelled'
    WHERE order_id_GulunovTG_A_07_24 = p_order_id;
END;
$$;