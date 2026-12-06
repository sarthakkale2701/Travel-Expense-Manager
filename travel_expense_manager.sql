
CREATE DATABASE travel_expense_manager;

USE travel_expense_manager;


CREATE TABLE trips (
    trip_id INT PRIMARY KEY AUTO_INCREMENT,
    trip_name VARCHAR(100) NOT NULL,
    destination VARCHAR(100) NOT NULL,
    start_date DATE,
    end_date DATE,
    budget DECIMAL(10,2)
);


CREATE TABLE categories (
    category_id INT PRIMARY KEY AUTO_INCREMENT,
    category_name VARCHAR(50) UNIQUE NOT NULL
);


CREATE TABLE expenses (
    expense_id INT PRIMARY KEY AUTO_INCREMENT,
    trip_id INT,
    category_id INT,
    expense_date DATE NOT NULL,
    description VARCHAR(255),
    amount DECIMAL(10,2) NOT NULL,
    payment_mode VARCHAR(30),

    FOREIGN KEY (trip_id)
    REFERENCES trips(trip_id),

    FOREIGN KEY (category_id)
    REFERENCES categories(category_id)
);


INSERT INTO categories (category_name)
VALUES
('Food'),
('Hotel'),
('Transport'),
('Shopping'),
('Fuel'),
('Other');


SHOW TABLES;

SELECT * FROM categories;

SELECT
    SUM(amount) AS Total_Expense
FROM expenses;



CREATE TABLE mileage (
    mileage_id INT PRIMARY KEY AUTO_INCREMENT,
    trip_id INT NOT NULL,
    travel_date DATE NOT NULL,
    vehicle_name VARCHAR(100),
    start_km DECIMAL(10,2) NOT NULL,
    end_km DECIMAL(10,2) NOT NULL,
    fuel_litres DECIMAL(10,2),
    fuel_cost DECIMAL(10,2),
    FOREIGN KEY (trip_id) REFERENCES trips(trip_id)
);


USE travel_expense_manager;

CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

