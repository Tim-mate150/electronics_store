-- ТАБЛИЦЫ --

-- 1. ПОЛЬЗОВАТЕЛИ: покупатели, менеджеры, администраторы ------
CREATE TABLE users_GulunovTG_A_07_24 (
    user_id_GulunovTG_A_07_24        SERIAL       PRIMARY KEY,
    login_GulunovTG_A_07_24          VARCHAR(50)  NOT NULL,
    password_hash_GulunovTG_A_07_24  VARCHAR(255) NOT NULL,
    user_name_GulunovTG_A_07_24      VARCHAR(150) NOT NULL,
    user_phone_GulunovTG_A_07_24     VARCHAR(20),
    user_email_GulunovTG_A_07_24     VARCHAR(100) NOT NULL,
    user_role_GulunovTG_A_07_24      VARCHAR(10)  NOT NULL DEFAULT 'customer',
    created_at_GulunovTG_A_07_24     TIMESTAMPTZ  NOT NULL DEFAULT now(),
    is_deleted_GulunovTG_A_07_24     BOOLEAN      NOT NULL DEFAULT FALSE,

    CONSTRAINT uq_users_login_GulunovTG_A_07_24
        UNIQUE (login_GulunovTG_A_07_24),
    CONSTRAINT uq_users_email_GulunovTG_A_07_24
        UNIQUE (user_email_GulunovTG_A_07_24),
    CONSTRAINT chk_users_role_GulunovTG_A_07_24
        CHECK (user_role_GulunovTG_A_07_24 IN ('customer','manager','admin')),
    CONSTRAINT chk_users_phone_GulunovTG_A_07_24
        CHECK (user_phone_GulunovTG_A_07_24 ~ '^\+?[0-9]{10,15}$')
);


-- 2. ПОСТАВЩИКИ ----------------------------------------------
CREATE TABLE suppliers_GulunovTG_A_07_24 (
    supplier_id_GulunovTG_A_07_24      SERIAL       PRIMARY KEY,
    supplier_name_GulunovTG_A_07_24    VARCHAR(150) NOT NULL,
    supplier_phone_GulunovTG_A_07_24   VARCHAR(20),
    supplier_address_GulunovTG_A_07_24 VARCHAR(255),
    supplier_type_GulunovTG_A_07_24    VARCHAR(20)  NOT NULL,
    is_deleted_GulunovTG_A_07_24       BOOLEAN      NOT NULL DEFAULT FALSE,

    CONSTRAINT chk_suppliers_type_GulunovTG_A_07_24
        CHECK (supplier_type_GulunovTG_A_07_24 IN ('производитель','дилер','дистрибьютор')),
    CONSTRAINT chk_suppliers_phone_GulunovTG_A_07_24
        CHECK (supplier_phone_GulunovTG_A_07_24 ~ '^\+?[0-9]{10,15}$')
);


-- 3. ТОВАРЫ ---------------------------------------------------
CREATE TABLE products_GulunovTG_A_07_24 (
    product_id_GulunovTG_A_07_24        SERIAL        PRIMARY KEY,
    product_name_GulunovTG_A_07_24      VARCHAR(150)  NOT NULL,
    product_model_GulunovTG_A_07_24     VARCHAR(100)  NOT NULL,
    manufacturer_GulunovTG_A_07_24      VARCHAR(100)  NOT NULL,
    price_GulunovTG_A_07_24             NUMERIC(10,2) NOT NULL,
    quantity_in_stock_GulunovTG_A_07_24 INTEGER       NOT NULL DEFAULT 0,
    warranty_months_GulunovTG_A_07_24   INTEGER       NOT NULL DEFAULT 12,
    category_GulunovTG_A_07_24          VARCHAR(50)   NOT NULL,
    is_deleted_GulunovTG_A_07_24        BOOLEAN       NOT NULL DEFAULT FALSE,
    supplier_id_GulunovTG_A_07_24       INTEGER       NOT NULL,
    employee_id_GulunovTG_A_07_24       INTEGER       NOT NULL,

    CONSTRAINT chk_products_price_GulunovTG_A_07_24
        CHECK (price_GulunovTG_A_07_24 > 0),
    CONSTRAINT chk_products_stock_GulunovTG_A_07_24
        CHECK (quantity_in_stock_GulunovTG_A_07_24 >= 0),
    CONSTRAINT chk_products_warranty_GulunovTG_A_07_24
        CHECK (warranty_months_GulunovTG_A_07_24 >= 0),
    CONSTRAINT chk_products_category_GulunovTG_A_07_24
        CHECK (category_GulunovTG_A_07_24 IN (
            'Крупная бытовая техника', 'Мелкая бытовая техника',
            'Бытовая электроника', 'Климатическая техника')),
    CONSTRAINT uq_products_model_GulunovTG_A_07_24
        UNIQUE (manufacturer_GulunovTG_A_07_24, product_model_GulunovTG_A_07_24),
    CONSTRAINT fk_products_supplier_GulunovTG_A_07_24
        FOREIGN KEY (supplier_id_GulunovTG_A_07_24)
        REFERENCES suppliers_GulunovTG_A_07_24 (supplier_id_GulunovTG_A_07_24)
        ON DELETE RESTRICT,
    CONSTRAINT fk_products_employee_GulunovTG_A_07_24
        FOREIGN KEY (employee_id_GulunovTG_A_07_24)
        REFERENCES users_GulunovTG_A_07_24 (user_id_GulunovTG_A_07_24)
        ON DELETE RESTRICT
);


-- 4. ЗАКАЗЫ ---------------------------------------------------
CREATE TABLE orders_GulunovTG_A_07_24 (
    order_id_GulunovTG_A_07_24         SERIAL       PRIMARY KEY,
    customer_id_GulunovTG_A_07_24      INTEGER      NOT NULL,
    status_GulunovTG_A_07_24           VARCHAR(15)  NOT NULL DEFAULT 'new',
    created_at_GulunovTG_A_07_24       TIMESTAMPTZ  NOT NULL DEFAULT now(),
    paid_at_GulunovTG_A_07_24          TIMESTAMPTZ,
    payment_method_GulunovTG_A_07_24   VARCHAR(20),
    receipt_number_GulunovTG_A_07_24   VARCHAR(30),
    delivery_address_GulunovTG_A_07_24 VARCHAR(255) NOT NULL,

    CONSTRAINT chk_orders_status_GulunovTG_A_07_24
        CHECK (status_GulunovTG_A_07_24 IN ('new','paid','delivered','cancelled')),
    CONSTRAINT chk_orders_payment_GulunovTG_A_07_24
        CHECK (payment_method_GulunovTG_A_07_24 IS NULL
               OR payment_method_GulunovTG_A_07_24 IN ('карта','СБП','кэш')),
    CONSTRAINT chk_orders_receipt_GulunovTG_A_07_24
        CHECK (receipt_number_GulunovTG_A_07_24 IS NULL
               OR paid_at_GulunovTG_A_07_24 IS NOT NULL),
    CONSTRAINT uq_orders_receipt_GulunovTG_A_07_24
        UNIQUE (receipt_number_GulunovTG_A_07_24),
    CONSTRAINT fk_orders_customer_GulunovTG_A_07_24
        FOREIGN KEY (customer_id_GulunovTG_A_07_24)
        REFERENCES users_GulunovTG_A_07_24 (user_id_GulunovTG_A_07_24)
        ON DELETE RESTRICT
);


-- 5. ПОЗИЦИИ ЗАКАЗА (ассоциативная сущность, разрешает M:N) ---
CREATE TABLE order_items_GulunovTG_A_07_24 (
    order_id_GulunovTG_A_07_24       INTEGER       NOT NULL,
    product_id_GulunovTG_A_07_24     INTEGER       NOT NULL,
    quantity_items_GulunovTG_A_07_24 INTEGER       NOT NULL,
    price_at_sale_GulunovTG_A_07_24  NUMERIC(10,2) NOT NULL,

    CONSTRAINT pk_order_items_GulunovTG_A_07_24
        PRIMARY KEY (order_id_GulunovTG_A_07_24, product_id_GulunovTG_A_07_24),
    CONSTRAINT chk_order_items_qty_GulunovTG_A_07_24
        CHECK (quantity_items_GulunovTG_A_07_24 > 0),
    CONSTRAINT chk_order_items_price_GulunovTG_A_07_24
        CHECK (price_at_sale_GulunovTG_A_07_24 > 0),
    CONSTRAINT fk_order_items_order_GulunovTG_A_07_24
        FOREIGN KEY (order_id_GulunovTG_A_07_24)
        REFERENCES orders_GulunovTG_A_07_24 (order_id_GulunovTG_A_07_24)
        ON DELETE CASCADE,
    CONSTRAINT fk_order_items_product_GulunovTG_A_07_24
        FOREIGN KEY (product_id_GulunovTG_A_07_24)
        REFERENCES products_GulunovTG_A_07_24 (product_id_GulunovTG_A_07_24)
        ON DELETE RESTRICT
);