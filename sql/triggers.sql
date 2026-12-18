-- ТРИГГЕРЫ И ИХ ФУНКЦИИ --

CREATE OR REPLACE FUNCTION tf_users_normalize_GulunovTG_A_07_24()
RETURNS TRIGGER
LANGUAGE plpgsql AS $$
BEGIN
    NEW.login_GulunovTG_A_07_24 := lower(trim(NEW.login_GulunovTG_A_07_24));
    NEW.user_name_GulunovTG_A_07_24 := trim(NEW.user_name_GulunovTG_A_07_24);
    NEW.user_email_GulunovTG_A_07_24 := lower(trim(NEW.user_email_GulunovTG_A_07_24));
    NEW.user_phone_GulunovTG_A_07_24 := py_normalize_phone_GulunovTG_A_07_24(NEW.user_phone_GulunovTG_A_07_24);
    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_users_normalize_GulunovTG_A_07_24
BEFORE INSERT OR UPDATE ON users_GulunovTG_A_07_24
FOR EACH ROW
EXECUTE FUNCTION tf_users_normalize_GulunovTG_A_07_24();


CREATE OR REPLACE FUNCTION tf_suppliers_normalize_GulunovTG_A_07_24()
RETURNS TRIGGER
LANGUAGE plpgsql AS $$
BEGIN
    NEW.supplier_name_GulunovTG_A_07_24 := trim(NEW.supplier_name_GulunovTG_A_07_24);
    NEW.supplier_address_GulunovTG_A_07_24 := trim(NEW.supplier_address_GulunovTG_A_07_24);
    NEW.supplier_phone_GulunovTG_A_07_24 := py_normalize_phone_GulunovTG_A_07_24(NEW.supplier_phone_GulunovTG_A_07_24);
    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_suppliers_normalize_GulunovTG_A_07_24
BEFORE INSERT OR UPDATE ON suppliers_GulunovTG_A_07_24
FOR EACH ROW
EXECUTE FUNCTION tf_suppliers_normalize_GulunovTG_A_07_24();


CREATE OR REPLACE FUNCTION tf_products_normalize_GulunovTG_A_07_24()
RETURNS TRIGGER LANGUAGE plpgsql AS $$
BEGIN
    NEW.product_name_GulunovTG_A_07_24 := trim(NEW.product_name_GulunovTG_A_07_24);
    NEW.product_model_GulunovTG_A_07_24 := upper(trim(NEW.product_model_GulunovTG_A_07_24));
    NEW.manufacturer_GulunovTG_A_07_24 := trim(NEW.manufacturer_GulunovTG_A_07_24);
    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_products_normalize_GulunovTG_A_07_24
BEFORE INSERT OR UPDATE ON products_GulunovTG_A_07_24
FOR EACH ROW
EXECUTE FUNCTION tf_products_normalize_GulunovTG_A_07_24();


CREATE OR REPLACE FUNCTION tf_orders_protect_GulunovTG_A_07_24()
RETURNS TRIGGER LANGUAGE plpgsql AS $$
BEGIN
    IF OLD.status_GulunovTG_A_07_24 IN ('paid','delivered') THEN
        RAISE EXCEPTION 'Оплаченный заказ нельзя удалить, только отменить';
    END IF;
    RETURN OLD;
END;
$$;

CREATE TRIGGER trg_orders_protect_GulunovTG_A_07_24
BEFORE DELETE ON orders_GulunovTG_A_07_24
FOR EACH ROW
EXECUTE FUNCTION tf_orders_protect_GulunovTG_A_07_24();


CREATE OR REPLACE FUNCTION tf_orders_pay_stock_GulunovTG_A_07_24()
RETURNS TRIGGER LANGUAGE plpgsql AS $$
BEGIN
    IF OLD.status_GulunovTG_A_07_24 = 'new' AND NEW.status_GulunovTG_A_07_24 = 'paid' THEN
        UPDATE products_GulunovTG_A_07_24 p
        SET quantity_in_stock_GulunovTG_A_07_24 =
            p.quantity_in_stock_GulunovTG_A_07_24 - i.quantity_items_GulunovTG_A_07_24
        FROM order_items_GulunovTG_A_07_24 i
        WHERE i.order_id_GulunovTG_A_07_24 = NEW.order_id_GulunovTG_A_07_24
          AND i.product_id_GulunovTG_A_07_24 = p.product_id_GulunovTG_A_07_24;
    END IF;
    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_orders_pay_stock_GulunovTG_A_07_24
BEFORE UPDATE OF status_GulunovTG_A_07_24 ON orders_GulunovTG_A_07_24
FOR EACH ROW
EXECUTE FUNCTION tf_orders_pay_stock_GulunovTG_A_07_24();


CREATE OR REPLACE FUNCTION tf_order_items_validate_GulunovTG_A_07_24()
RETURNS TRIGGER LANGUAGE plpgsql AS $$
DECLARE
    v_status VARCHAR(15);
    v_price  NUMERIC(10,2);
    v_stock  INTEGER;
    v_arch   BOOLEAN;
	v_name   VARCHAR(150);
BEGIN
    SELECT status_GulunovTG_A_07_24 INTO v_status
    FROM orders_GulunovTG_A_07_24
    WHERE order_id_GulunovTG_A_07_24 = NEW.order_id_GulunovTG_A_07_24;
    IF v_status IS NULL OR v_status <> 'new' THEN
        RAISE EXCEPTION 'Заказ не найден или уже оплачен';
    END IF;

    SELECT price_GulunovTG_A_07_24, quantity_in_stock_GulunovTG_A_07_24,
           is_deleted_GulunovTG_A_07_24, product_name_GulunovTG_A_07_24
      INTO v_price, v_stock, v_arch, v_name
    FROM products_GulunovTG_A_07_24
    WHERE product_id_GulunovTG_A_07_24 = NEW.product_id_GulunovTG_A_07_24;
    IF v_arch THEN
        RAISE EXCEPTION 'Товар % снят с продажи', v_name;
    END IF;
    IF v_stock < p_qty THEN
        RAISE EXCEPTION 'Товара % на складе только % шт.', v_name, v_stock;
    END IF;
    NEW.price_at_sale_GulunovTG_A_07_24 := v_price;
    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_order_items_validate_GulunovTG_A_07_24
BEFORE INSERT ON order_items_GulunovTG_A_07_24
FOR EACH ROW
EXECUTE FUNCTION tf_order_items_validate_GulunovTG_A_07_24();