-- ИНДЕКСЫ --

CREATE INDEX idx_products_catalog_GulunovTG_A_07_24
    ON products_GulunovTG_A_07_24 (category_GulunovTG_A_07_24, price_GulunovTG_A_07_24)
    WHERE is_deleted_GulunovTG_A_07_24 = FALSE;

CREATE INDEX idx_products_supplier_GulunovTG_A_07_24
    ON products_GulunovTG_A_07_24 (supplier_id_GulunovTG_A_07_24);

CREATE INDEX idx_orders_customer_GulunovTG_A_07_24
    ON orders_GulunovTG_A_07_24 (customer_id_GulunovTG_A_07_24);

CREATE INDEX idx_orders_paid_GulunovTG_A_07_24
    ON orders_GulunovTG_A_07_24 (status_GulunovTG_A_07_24, paid_at_GulunovTG_A_07_24);