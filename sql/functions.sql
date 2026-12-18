-- ХРАНИМЫЕ ФУНКЦИИ --

CREATE OR REPLACE FUNCTION f_order_total_GulunovTG_A_07_24(p_order_id INTEGER)
RETURNS NUMERIC(12,2)
LANGUAGE plpgsql STABLE
AS $$
DECLARE
    v_total NUMERIC(12,2);
BEGIN
    SELECT COALESCE(SUM(quantity_items_GulunovTG_A_07_24 * price_at_sale_GulunovTG_A_07_24), 0)
      INTO v_total
    FROM order_items_GulunovTG_A_07_24
    WHERE order_id_GulunovTG_A_07_24 = p_order_id;

    RETURN v_total;
END;
$$;


CREATE OR REPLACE FUNCTION f_revenue_by_period_GulunovTG_A_07_24(
    p_from TIMESTAMPTZ, p_to TIMESTAMPTZ)
RETURNS TABLE (category VARCHAR(50), units BIGINT, revenue NUMERIC(12,2))
LANGUAGE plpgsql STABLE
AS $$
BEGIN
    RETURN QUERY
    SELECT p.category_GulunovTG_A_07_24,
           SUM(i.quantity_items_GulunovTG_A_07_24),
           SUM(i.quantity_items_GulunovTG_A_07_24 * i.price_at_sale_GulunovTG_A_07_24)
    FROM order_items_GulunovTG_A_07_24 i
    JOIN orders_GulunovTG_A_07_24   o ON o.order_id_GulunovTG_A_07_24 = i.order_id_GulunovTG_A_07_24
    JOIN products_GulunovTG_A_07_24 p ON p.product_id_GulunovTG_A_07_24 = i.product_id_GulunovTG_A_07_24
    WHERE o.status_GulunovTG_A_07_24 IN ('paid','delivered')
      AND o.paid_at_GulunovTG_A_07_24 >= p_from
      AND o.paid_at_GulunovTG_A_07_24 <  p_to
    GROUP BY p.category_GulunovTG_A_07_24
    ORDER BY 3 DESC;
END;
$$;


CREATE OR REPLACE FUNCTION py_normalize_phone_GulunovTG_A_07_24(p_phone TEXT)
RETURNS TEXT LANGUAGE plpython3u IMMUTABLE AS $$
    if p_phone is None:
        return None
    digits = ''.join(ch for ch in p_phone if ch.isdigit())
    if not digits:
        return None
    if len(digits) == 11 and digits[0] == '8':
        digits = '7' + digits[1:]
    if len(digits) == 10:
        digits = '7' + digits
    if len(digits) == 11 and digits[0] == '7':
        return '+' + digits
    return p_phone
$$;