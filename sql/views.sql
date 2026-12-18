-- ПРЕДСТАВЛЕНИЯ --

CREATE OR REPLACE VIEW v_catalog_customer_GulunovTG_A_07_24 AS
SELECT p.product_id_GulunovTG_A_07_24        AS product_id,
       p.product_name_GulunovTG_A_07_24      AS product_name,
       p.product_model_GulunovTG_A_07_24     AS model,
       p.manufacturer_GulunovTG_A_07_24      AS manufacturer,
       p.category_GulunovTG_A_07_24          AS category,
       p.price_GulunovTG_A_07_24             AS price,
       p.warranty_months_GulunovTG_A_07_24   AS warranty_months,
       p.quantity_in_stock_GulunovTG_A_07_24 AS in_stock
FROM products_GulunovTG_A_07_24 p
WHERE p.is_deleted_GulunovTG_A_07_24 = FALSE;


CREATE OR REPLACE VIEW v_catalog_staff_GulunovTG_A_07_24 AS
SELECT p.product_id_GulunovTG_A_07_24        AS product_id,
       p.product_name_GulunovTG_A_07_24      AS product_name,
       p.product_model_GulunovTG_A_07_24     AS model,
       p.manufacturer_GulunovTG_A_07_24      AS manufacturer,
       p.category_GulunovTG_A_07_24          AS category,
       p.price_GulunovTG_A_07_24             AS price,
       p.quantity_in_stock_GulunovTG_A_07_24 AS in_stock,
       p.warranty_months_GulunovTG_A_07_24   AS warranty_months,
       p.is_deleted_GulunovTG_A_07_24        AS is_archived,
       s.supplier_name_GulunovTG_A_07_24     AS supplier
FROM products_GulunovTG_A_07_24 p
JOIN suppliers_GulunovTG_A_07_24 s
  ON s.supplier_id_GulunovTG_A_07_24 = p.supplier_id_GulunovTG_A_07_24;


CREATE OR REPLACE VIEW v_orders_customer_GulunovTG_A_07_24 AS
SELECT o.order_id_GulunovTG_A_07_24         AS order_id,
       o.customer_id_GulunovTG_A_07_24      AS customer_id,
       o.status_GulunovTG_A_07_24           AS status,
       o.created_at_GulunovTG_A_07_24       AS created_at,
       o.delivery_address_GulunovTG_A_07_24 AS delivery_address,
       o.receipt_number_GulunovTG_A_07_24   AS receipt_number,
       f_order_total_GulunovTG_A_07_24(o.order_id_GulunovTG_A_07_24) AS total,
       (SELECT count(*) FROM order_items_GulunovTG_A_07_24 i
         WHERE i.order_id_GulunovTG_A_07_24 = o.order_id_GulunovTG_A_07_24) AS items_count
FROM orders_GulunovTG_A_07_24 o;


CREATE OR REPLACE VIEW v_orders_manager_GulunovTG_A_07_24 AS
SELECT o.order_id_GulunovTG_A_07_24         AS order_id,
       u.user_name_GulunovTG_A_07_24        AS customer_name,
       u.user_phone_GulunovTG_A_07_24       AS customer_phone,
       o.status_GulunovTG_A_07_24           AS status,
       o.created_at_GulunovTG_A_07_24       AS created_at,
       o.delivery_address_GulunovTG_A_07_24 AS delivery_address,
       (SELECT count(*) FROM order_items_GulunovTG_A_07_24 i
         WHERE i.order_id_GulunovTG_A_07_24 = o.order_id_GulunovTG_A_07_24) AS items_count
FROM orders_GulunovTG_A_07_24 o
JOIN users_GulunovTG_A_07_24 u
  ON u.user_id_GulunovTG_A_07_24 = o.customer_id_GulunovTG_A_07_24;


CREATE OR REPLACE VIEW v_orders_admin_GulunovTG_A_07_24 AS
SELECT o.order_id_GulunovTG_A_07_24          AS order_id,
       o.customer_id_GulunovTG_A_07_24       AS customer_id,
       u.login_GulunovTG_A_07_24             AS customer_login,
       u.user_name_GulunovTG_A_07_24         AS customer_name,
       o.status_GulunovTG_A_07_24            AS status,
       o.created_at_GulunovTG_A_07_24        AS created_at,
       o.paid_at_GulunovTG_A_07_24           AS paid_at,
       o.payment_method_GulunovTG_A_07_24    AS payment_method,
       o.receipt_number_GulunovTG_A_07_24    AS receipt_number,
       o.delivery_address_GulunovTG_A_07_24  AS delivery_address,
       f_order_total_GulunovTG_A_07_24(o.order_id_GulunovTG_A_07_24) AS total,
       (SELECT COUNT(*) FROM order_items_GulunovTG_A_07_24 i
        WHERE i.order_id_GulunovTG_A_07_24 = o.order_id_GulunovTG_A_07_24) AS items_count
FROM orders_GulunovTG_A_07_24 o
JOIN users_GulunovTG_A_07_24 u
  ON u.user_id_GulunovTG_A_07_24 = o.customer_id_GulunovTG_A_07_24;


CREATE OR REPLACE VIEW v_order_items_GulunovTG_A_07_24 AS
SELECT i.order_id_GulunovTG_A_07_24     AS order_id,
       i.product_id_GulunovTG_A_07_24   AS product_id,
       p.product_name_GulunovTG_A_07_24 AS product_name,
       p.product_model_GulunovTG_A_07_24 AS model,
       p.category_GulunovTG_A_07_24     AS category,
       i.quantity_items_GulunovTG_A_07_24 AS quantity,
       i.price_at_sale_GulunovTG_A_07_24  AS price_at_sale,
       i.quantity_items_GulunovTG_A_07_24 * i.price_at_sale_GulunovTG_A_07_24 AS line_total,
       o.status_GulunovTG_A_07_24       AS order_status
FROM order_items_GulunovTG_A_07_24 i
JOIN products_GulunovTG_A_07_24 p ON p.product_id_GulunovTG_A_07_24 = i.product_id_GulunovTG_A_07_24
JOIN orders_GulunovTG_A_07_24   o ON o.order_id_GulunovTG_A_07_24   = i.order_id_GulunovTG_A_07_24;