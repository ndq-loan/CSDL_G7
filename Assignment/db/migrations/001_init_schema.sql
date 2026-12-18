-- Cột <<ENUM>> trong ERD sử dụng VARCHAR + CHECK

CREATE TABLE customers (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    phone       VARCHAR(15)  NOT NULL UNIQUE,
    email       VARCHAR(255) UNIQUE,
    created_at  TIMESTAMP    NOT NULL DEFAULT now()
);

CREATE TABLE customer_addresses (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id BIGINT NOT NULL REFERENCES customers(id) ON DELETE CASCADE,  -- ON DELETE CASCADE : khi customer bị xóa thì record có dính khóa ngoại cũng sẽ xóa theo
    label       VARCHAR(30),
    address     TEXT   NOT NULL,
    ward        VARCHAR(50),
    latitude    DECIMAL(10,7),
    longitude   DECIMAL(10,7),
    is_default  BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE restaurants (
    id            BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name          VARCHAR(150) NOT NULL,
    address       TEXT         NOT NULL,
    phone         VARCHAR(15),
    rating        DECIMAL(3,2),                    -- DERIVED: tính từ bảng reviews
    total_reviews INTEGER      NOT NULL DEFAULT 0, -- DERIVED
    is_available  BOOLEAN      NOT NULL DEFAULT TRUE,
    latitude      DECIMAL(10,7),
    longitude     DECIMAL(10,7)
);

CREATE TABLE dishes (
    id            BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    restaurant_id BIGINT       NOT NULL REFERENCES restaurants(id),
    name          VARCHAR(150) NOT NULL,
    description   TEXT,
    unit_price    DECIMAL(15,2) NOT NULL CHECK (unit_price >= 0),
    rating        DECIMAL(3,2),                 -- DERIVED
    is_available  BOOLEAN      NOT NULL DEFAULT TRUE
);

CREATE TABLE shippers (
    id                BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name              VARCHAR(100) NOT NULL,
    phone             VARCHAR(15)  NOT NULL,
    car_no            VARCHAR(50)  NOT NULL,
    status            VARCHAR(20)  NOT NULL DEFAULT 'offline'
                      CHECK (status IN ('offline', 'available', 'busy')),
    rating            DECIMAL(3,2),
    current_latitude  DECIMAL(10,7),
    current_longitude DECIMAL(10,7)
);

CREATE TABLE orders (
    id                 BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id        BIGINT NOT NULL REFERENCES customers(id),
    restaurant_id      BIGINT NOT NULL REFERENCES restaurants(id),
    order_code         VARCHAR(50) NOT NULL UNIQUE,
    status             VARCHAR(20) NOT NULL DEFAULT 'pending'
                       CHECK (status IN ('pending', 'confirmed', 'preparing',
                                         'shipping', 'delivered', 'cancelled')),
    note               TEXT,

    -- snapshot địa chỉ giao (không phụ thuộc customer_addresses sau này)
    delivery_address   TEXT NOT NULL,
    delivery_latitude  DECIMAL(10,7),
    delivery_longitude DECIMAL(10,7),

    -- quá trình thanh toán
    payment_method     VARCHAR(20) NOT NULL DEFAULT 'cod'
                       CHECK (payment_method IN ('cod', 'bank_transfer', 'e_wallet')),
    payment_status     VARCHAR(20) NOT NULL DEFAULT 'unpaid'
                       CHECK (payment_status IN ('unpaid', 'paid', 'refunded')),
    -- Chi phí
    total_amount       DECIMAL(15,2) NOT NULL,
    delivery_fee       DECIMAL(15,2) NOT NULL DEFAULT 0,
    discount_amount    DECIMAL(15,2) NOT NULL DEFAULT 0,
    final_amount       DECIMAL(15,2) NOT NULL,

    created_at         TIMESTAMP NOT NULL DEFAULT now(),
    updated_at         TIMESTAMP NOT NULL DEFAULT now(),
    deleted_at         TIMESTAMP
);

-- ORDER_ITEMS (sub)
CREATE TABLE order_items (
    order_id   BIGINT NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    dish_id    BIGINT NOT NULL REFERENCES dishes(id),
    quantity   INTEGER NOT NULL CHECK (quantity > 0),
    unit_price DECIMAL(15,2) NOT NULL,
    PRIMARY KEY (order_id, dish_id)
);

-- ORDER_SHIPPING (sub)
CREATE TABLE order_shipping (
    order_id           BIGINT PRIMARY KEY REFERENCES orders(id) ON DELETE CASCADE,
    shipper_id         BIGINT NOT NULL REFERENCES shippers(id),
    cod_collected      BOOLEAN NOT NULL DEFAULT FALSE,
    message_to_shipper TEXT,
    assigned_at        TIMESTAMP NOT NULL DEFAULT now(),
    pickup_at          TIMESTAMP,
    delivered_at       TIMESTAMP
);

CREATE TABLE coupons (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    restaurant_id   BIGINT REFERENCES restaurants(id),   -- NULL = mã dùng toàn hệ thống
    discount_code   VARCHAR(15) NOT NULL UNIQUE,
    discount_type   VARCHAR(20) NOT NULL CHECK (discount_type IN ('percent', 'fixed')),
    discount_value  DECIMAL(15,2) NOT NULL,
    min_order_value DECIMAL(15,2),
    max_discount    DECIMAL(15,2),
    start_date      TIMESTAMP,
    end_date        TIMESTAMP,
    usage_limit     INTEGER,
    used_count      INTEGER NOT NULL DEFAULT 0,
    is_active       BOOLEAN NOT NULL DEFAULT TRUE
);

-- ORDER_COUPONS (sub)
CREATE TABLE order_coupons (
    order_id        BIGINT NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    coupon_id       BIGINT NOT NULL REFERENCES coupons(id),
    discount_amount DECIMAL(15,2) NOT NULL,
    PRIMARY KEY (order_id, coupon_id)
);

CREATE TABLE reviews (
    id            BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id      BIGINT NOT NULL REFERENCES orders(id),
    customer_id   BIGINT NOT NULL REFERENCES customers(id),
    restaurant_id BIGINT REFERENCES restaurants(id),
    shipper_id    BIGINT REFERENCES shippers(id),
    rating        SMALLINT NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment       TEXT,
    created_at    TIMESTAMP NOT NULL DEFAULT now()
);

-- Indexer
CREATE INDEX idx_customer_addresses_customer ON customer_addresses(customer_id);
CREATE INDEX idx_dishes_restaurant           ON dishes(restaurant_id);
CREATE INDEX idx_orders_customer             ON orders(customer_id);
CREATE INDEX idx_orders_restaurant           ON orders(restaurant_id);
CREATE INDEX idx_orders_status               ON orders(status) WHERE deleted_at IS NULL;
CREATE INDEX idx_order_shipping_shipper      ON order_shipping(shipper_id);
CREATE INDEX idx_reviews_restaurant          ON reviews(restaurant_id);
CREATE INDEX idx_reviews_shipper             ON reviews(shipper_id);
