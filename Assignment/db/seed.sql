-- seed.sql: dữ liệu mẫu để thử giao diện. Chỉ được nạp khi các bảng còn trống
-- (xem database.seed_if_empty). Tắt bằng SEED_DATA=false trong .env.

INSERT INTO customers (name, phone, email) VALUES
    ('Nguyễn Văn An', '0901000001', 'an@example.com'),
    ('Trần Thị Bình', '0901000002', 'binh@example.com'),
    ('Lê Hoàng Cường', '0901000003', NULL);

INSERT INTO customer_addresses (customer_id, label, address, ward, latitude, longitude, is_default)
SELECT c.id, a.label, a.address, a.ward, a.lat, a.lng, TRUE
FROM (VALUES
    ('0901000001', 'Nhà',        '12 Lê Lợi, Quận 1, TP.HCM',          'Bến Thành', 10.7731000, 106.6980000),
    ('0901000002', 'Công ty',    '45 Nguyễn Huệ, Quận 1, TP.HCM',      'Bến Nghé',  10.7745000, 106.7032000),
    ('0901000003', 'Nhà',        '88 Pasteur, Quận 3, TP.HCM',         'Phường 6',  10.7880000, 106.6820000)
) AS a(phone, label, address, ward, lat, lng)
JOIN customers c ON c.phone = a.phone;

INSERT INTO restaurants (name, address, phone, rating, total_reviews, latitude, longitude) VALUES
    ('Phở Bà Tư',       '25 Hai Bà Trưng, Quận 1, TP.HCM',  '0281111111', 4.50, 120, 10.7750000, 106.7000000),
    ('Cơm Tấm Cô Ba',   '102 Nguyễn Thị Minh Khai, Quận 3', '0282222222', 4.20,  85, 10.7820000, 106.6900000),
    ('Bún Chả 36',      '7 Võ Văn Tần, Quận 3, TP.HCM',     '0283333333', 4.70,  60, 10.7840000, 106.6870000);

INSERT INTO dishes (restaurant_id, name, description, unit_price)
SELECT r.id, d.name, d.description, d.price
FROM (VALUES
    ('Phở Bà Tư',     'Phở bò tái',        'Nước dùng hầm xương 12 giờ',        55000),
    ('Phở Bà Tư',     'Phở bò chín',       'Bò chín nạm gầu',                    55000),
    ('Phở Bà Tư',     'Quẩy',              'Quẩy giòn ăn kèm',                    5000),
    ('Cơm Tấm Cô Ba', 'Cơm tấm sườn bì chả','Sườn nướng, bì, chả trứng',         50000),
    ('Cơm Tấm Cô Ba', 'Cơm tấm sườn trứng', 'Sườn nướng và trứng ốp la',         45000),
    ('Cơm Tấm Cô Ba', 'Canh khổ qua',       'Canh khổ qua nhồi thịt',             20000),
    ('Bún Chả 36',    'Bún chả',            'Chả viên, chả miếng nướng than',     60000),
    ('Bún Chả 36',    'Nem cua bể',         'Nem rán nhân cua',                   35000)
) AS d(restaurant, name, description, price)
JOIN restaurants r ON r.name = d.restaurant;

INSERT INTO shippers (name, phone, car_no, status, rating, current_latitude, current_longitude) VALUES
    ('Phạm Minh Dũng', '0912000001', '59X1-123.45', 'available', 4.80, 10.7769000, 106.7009000),
    ('Võ Thanh Em',    '0912000002', '59X2-678.90', 'available', 4.60, 10.7800000, 106.6950000);

INSERT INTO coupons (restaurant_id, discount_code, discount_type, discount_value,
                     min_order_value, max_discount, usage_limit)
VALUES
    (NULL, 'WELCOME10', 'percent', 10, 50000, 30000, 100),
    (NULL, 'FREESHIP15', 'fixed',  15000, 80000, NULL, 100);
