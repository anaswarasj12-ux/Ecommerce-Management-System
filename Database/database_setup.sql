USE ecommerce_db;

SELECT DATABASE();


USE ecommerce_db;

-- 1. Customers table
CREATE TABLE customers (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(15),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Categories table
CREATE TABLE categories (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(100) NOT NULL UNIQUE
);

-- 3. Products table
CREATE TABLE products (
    product_id INT AUTO_INCREMENT PRIMARY KEY,
    product_name VARCHAR(150) NOT NULL,
    category_id INT,
    description TEXT,
    price DECIMAL(10,2) NOT NULL,
    stock_quantity INT NOT NULL DEFAULT 0,
    image_url VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id)
        REFERENCES categories(category_id),
    CHECK (price >= 0),
    CHECK (stock_quantity >= 0)
);

-- 4. Shopping carts table
CREATE TABLE carts (
    cart_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id)
);

-- 5. Cart items table
CREATE TABLE cart_items (
    cart_item_id INT AUTO_INCREMENT PRIMARY KEY,
    cart_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL DEFAULT 1,
    FOREIGN KEY (cart_id)
        REFERENCES carts(cart_id),
    FOREIGN KEY (product_id)
        REFERENCES products(product_id),
    UNIQUE (cart_id, product_id),
    CHECK (quantity > 0)
);

-- 6. Orders table
CREATE TABLE orders (
    order_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    total_amount DECIMAL(10,2) NOT NULL,
    delivery_address TEXT NOT NULL,
    order_status ENUM(
        'Pending',
        'Processing',
        'Shipped',
        'Delivered',
        'Cancelled'
    ) DEFAULT 'Pending',
    FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id),
    CHECK (total_amount >= 0)
);

-- 7. Order items table
CREATE TABLE order_items (
    order_item_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (order_id)
        REFERENCES orders(order_id),
    FOREIGN KEY (product_id)
        REFERENCES products(product_id),
    CHECK (quantity > 0),
    CHECK (unit_price >= 0)
);

-- 8. Payments table
CREATE TABLE payments (
    payment_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    payment_method ENUM(
        'UPI',
        'Card',
        'Cash on Delivery'
    ) NOT NULL,
    payment_status ENUM(
        'Pending',
        'Paid',
        'Failed',
        'Refunded'
    ) DEFAULT 'Pending',
    payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    transaction_reference VARCHAR(100),
    FOREIGN KEY (order_id)
        REFERENCES orders(order_id)
);


SHOW TABLES;



USE ecommerce_db;

INSERT INTO customers
(full_name, email, phone)
VALUES
('Ananya Menon', 'ananya@example.com', '9876500001'),
('Rahul Nair', 'rahul@example.com', '9876500002'),
('Meera Thomas', 'meera@example.com', '9876500003'),
('Arjun Kumar', 'arjun@example.com', '9876500004'),
('Diya Joseph', 'diya@example.com', '9876500005');


INSERT INTO categories (category_name)
VALUES
('Electronics'),
('Fashion'),
('Home Appliances'),
('Books'),
('Accessories');



INSERT INTO products
(product_name, category_id, description, price, stock_quantity)
VALUES
('Wireless Mouse', 1, 'Ergonomic wireless mouse', 599.00, 50),
('Bluetooth Headphones', 1, 'Wireless headphones', 1499.00, 30),
('Smart Watch', 1, 'Digital fitness smartwatch', 2499.00, 20),
('Cotton T-Shirt', 2, 'Comfortable cotton T-shirt', 499.00, 40),
('Casual Sneakers', 2, 'Everyday casual footwear', 1299.00, 25),
('Mixer Grinder', 3, 'Kitchen mixer grinder', 2499.00, 15),
('Electric Kettle', 3, 'Stainless steel kettle', 899.00, 20),
('Python Programming', 4, 'Beginner programming book', 550.00, 35),
('Data Science Basics', 4, 'Introduction to data science', 650.00, 25),
('Backpack', 5, 'Everyday travel backpack', 799.00, 30);



INSERT INTO carts (customer_id)
VALUES
(1),
(2),
(3),
(4),
(5);


SELECT * FROM customers;

SELECT * FROM categories;

SELECT * FROM products;

SELECT * FROM carts;

SELECT product_name, price
FROM products
WHERE price < 1000;
DESCRIBE products;
DESCRIBE categories;
UPDATE products
SET image_url = CASE product_id
    WHEN 1 THEN 'https://placehold.co/300x200?text=Wireless+Mouse'
    WHEN 2 THEN 'https://placehold.co/300x200?text=Headphones'
    WHEN 3 THEN 'https://placehold.co/300x200?text=Smart+Watch'
    WHEN 4 THEN 'https://placehold.co/300x200?text=T-Shirt'
    WHEN 5 THEN 'https://placehold.co/300x200?text=Sneakers'
    WHEN 6 THEN 'https://placehold.co/300x200?text=Mixer+Grinder'
    WHEN 7 THEN 'https://placehold.co/300x200?text=Electric+Kettle'
    WHEN 8 THEN 'https://placehold.co/300x200?text=Python+Book'
    WHEN 9 THEN 'https://placehold.co/300x200?text=Data+Science'
    WHEN 10 THEN 'https://placehold.co/300x200?text=Backpack'
END;



UPDATE products
SET image_url = CASE product_id
    WHEN 1 THEN 'https://placehold.co/300x200?text=Wireless+Mouse'
    WHEN 2 THEN 'https://placehold.co/300x200?text=Headphones'
    WHEN 3 THEN 'https://placehold.co/300x200?text=Smart+Watch'
    WHEN 4 THEN 'https://placehold.co/300x200?text=T-Shirt'
    WHEN 5 THEN 'https://placehold.co/300x200?text=Sneakers'
    WHEN 6 THEN 'https://placehold.co/300x200?text=Mixer+Grinder'
    WHEN 7 THEN 'https://placehold.co/300x200?text=Electric+Kettle'
    WHEN 8 THEN 'https://placehold.co/300x200?text=Python+Book'
    WHEN 9 THEN 'https://placehold.co/300x200?text=Data+Science'
    WHEN 10 THEN 'https://placehold.co/300x200?text=Backpack'
END
WHERE product_id BETWEEN 1 AND 10;



UPDATE products
SET image_url = NULL
WHERE product_id > 0;

UPDATE products
SET image_url = CASE product_id
    WHEN 1 THEN '/static/images/mouse.jpg'
    WHEN 2 THEN '/static/images/headphones.png'
    WHEN 3 THEN '/static/images/smartwatch.png'
    WHEN 4 THEN '/static/images/tshirt.png'
    WHEN 5 THEN '/static/images/sneaker.png'
    WHEN 6 THEN '/static/images/mixer.jpeg'
    WHEN 7 THEN '/static/images/kettle.jpg'
    WHEN 8 THEN '/static/images/python_book.jpg'
    WHEN 9 THEN '/static/images/data_science.png'
    WHEN 10 THEN '/static/images/backpack.jpg'
    ELSE image_url
END
WHERE product_id BETWEEN 1 AND 10;


SELECT product_id, product_name, image_url
FROM products;

SELECT product_id, product_name, image_url
FROM products
WHERE product_name = 'Mixer Grinder';
USE ecommerce_db;

DESCRIBE carts;
DESCRIBE cart_items;
USE ecommerce_db;

SELECT cart_id, customer_id
FROM carts
ORDER BY cart_id;

DESCRIBE orders;

DESCRIBE order_items;


DESCRIBE payments;
DESCRIBE orders;

SELECT * FROM orders
ORDER BY order_id DESC;

SELECT * FROM order_items
ORDER BY order_item_id DESC;

SELECT * FROM payments
ORDER BY payment_id DESC;

SELECT product_id, product_name, stock_quantity
FROM products;

SELECT * FROM cart_items;
SELECT *
FROM payments
WHERE order_id = 2;
SHOW TABLES LIKE 'admins';

USE ecommerce_db;

SHOW 
TABLES LIKE 'admins';

USE ecommerce_db;

CREATE TABLE admins (
    admin_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
DESCRIBE admins;
DESCRIBE customers;
USE ecommerce_db;

ALTER TABLE customers
ADD COLUMN password_hash VARCHAR(255) NOT NULL;
DESCRIBE customers;
USE ecommerce_db;

SHOW TABLES;

USE ecommerce_db;

DESCRIBE customers;
DESCRIBE products;
DESCRIBE categories;
DESCRIBE carts;
DESCRIBE cart_items;
DESCRIBE orders;
DESCRIBE order_items;
DESCRIBE payments;
DESCRIBE admins;

SELECT
    TABLE_NAME,
    COLUMN_NAME,
    CONSTRAINT_NAME,
    REFERENCED_TABLE_NAME,
    REFERENCED_COLUMN_NAME
FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE
WHERE TABLE_SCHEMA = 'ecommerce_db'
  AND REFERENCED_TABLE_NAME IS NOT NULL
ORDER BY TABLE_NAME;
SHOW DATABASES;
USE ecommerce_db;

SHOW TABLES;


USE ecommerce_db;
SELECT * FROM customers;
SELECT * FROM products;
SELECT
    customers.customer_id,
    customers.full_name,
    orders.order_id,
    orders.total_amount,
    orders.order_status
FROM customers
INNER JOIN orders
ON customers.customer_id = orders.customer_id;


USE ecommerce_db;

USE ecommerce_db;

SELECT
    customers.customer_id,
    customers.full_name,
    orders.order_id,
    orders.total_amount,
    orders.order_status
FROM customers
INNER JOIN orders
ON customers.customer_id = orders.customer_id;


USE ecommerce_db;

SELECT
    customers.customer_id,
    customers.full_name,
    COUNT(orders.order_id) AS total_orders
FROM customers
LEFT JOIN orders
ON customers.customer_id = orders.customer_id
GROUP BY
    customers.customer_id,
    customers.full_name;
    
    
    USE ecommerce_db;

SELECT
    SUM(total_amount) AS total_sales
FROM orders;
USE ecommerce_db;

SELECT
    AVG(total_amount) AS average_order_value
FROM orders;
USE ecommerce_db;

SELECT
    MAX(total_amount) AS highest_order
FROM orders;
USE ecommerce_db;

SELECT
    MIN(total_amount) AS lowest_order
FROM orders;
USE ecommerce_db;

SELECT
    product_id,
    product_name,
    price
FROM products
ORDER BY price DESC;

SELECT
    product_id,
    product_name,
    price
FROM products
ORDER BY price ASC;

SELECT
    product_id,
    product_name,
    price
FROM products
WHERE price > 800
ORDER BY price DESC;

SELECT
    product_id,
    product_name,
    price
FROM products
ORDER BY price DESC
LIMIT 3;

SELECT DISTINCT category_id
FROM products;

SELECT
    category_id,
    COUNT(product_id) AS total_products
FROM products
GROUP BY category_id;

SELECT
    category_id,
    SUM(stock_quantity) AS total_stock
FROM products
GROUP BY category_id;

SELECT
    category_id,
    SUM(stock_quantity) AS total_stock
FROM products
GROUP BY category_id
HAVING SUM(stock_quantity) > 50;

SELECT
    category_id,
    AVG(price) AS average_price
FROM products
GROUP BY category_id;

SELECT
    category_id,
    MIN(price) AS lowest_price,
    MAX(price) AS highest_price
FROM products
GROUP BY category_id;

SELECT
    category_id,
    COUNT(product_id) AS total_products,
    AVG(price) AS average_price,
    SUM(stock_quantity) AS total_stock
FROM products
GROUP BY category_id;

SELECT
    category_id,
    SUM(stock_quantity) AS total_stock
FROM products
GROUP BY category_id
ORDER BY total_stock DESC;

SELECT
    products.product_name,
    categories.category_name,
    order_items.quantity
FROM products
INNER JOIN categories
    ON products.category_id = categories.category_id
INNER JOIN order_items
    ON products.product_id = order_items.product_id;
    
    
    SELECT
    products.product_name,
    SUM(order_items.quantity) AS total_sold
FROM products
INNER JOIN order_items
    ON products.product_id = order_items.product_id
GROUP BY products.product_id, products.product_name
ORDER BY total_sold DESC;

SELECT
    products.product_name,
    SUM(order_items.quantity * order_items.unit_price) AS total_revenue
FROM products
INNER JOIN order_items
    ON products.product_id = order_items.product_id
GROUP BY products.product_id, products.product_name
ORDER BY total_revenue DESC;

SELECT
    customers.customer_id,
    customers.full_name,
    SUM(orders.total_amount) AS total_spent
FROM customers
INNER JOIN orders
    ON customers.customer_id = orders.customer_id
GROUP BY customers.customer_id, customers.full_name
ORDER BY total_spent DESC;

SELECT
    customers.customer_id,
    customers.full_name,
    orders.order_id,
    orders.total_amount
FROM customers
LEFT JOIN orders
    ON customers.customer_id = orders.customer_id;
    
    
    SELECT
    customers.customer_id,
    customers.full_name,
    COALESCE(orders.total_amount, 0) AS order_amount
FROM customers
LEFT JOIN orders
    ON customers.customer_id = orders.customer_id;
    
    SELECT
    customers.customer_id,
    customers.full_name,
    COUNT(orders.order_id) AS total_orders
FROM customers
LEFT JOIN orders
    ON customers.customer_id = orders.customer_id
GROUP BY customers.customer_id, customers.full_name
ORDER BY total_orders DESC;

SELECT
    customers.customer_id,
    customers.full_name
FROM customers
LEFT JOIN orders
    ON customers.customer_id = orders.customer_id
WHERE orders.order_id IS NULL;