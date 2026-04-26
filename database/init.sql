-- Create database
CREATE DATABASE bus_booking_system;
USE bus_booking_system;

-- Users table
CREATE TABLE users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    phone VARCHAR(15),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Buses table
CREATE TABLE buses (
    bus_id INT PRIMARY KEY AUTO_INCREMENT,
    bus_name VARCHAR(100) NOT NULL,
    source_city VARCHAR(50) NOT NULL,
    destination_city VARCHAR(50) NOT NULL,
    departure_time DATETIME NOT NULL,
    arrival_time DATETIME NOT NULL,
    total_seats INT NOT NULL,
    available_seats INT NOT NULL,
    fare DECIMAL(10,2) NOT NULL,
    bus_type VARCHAR(50)
);

-- Bookings table
CREATE TABLE bookings (
    booking_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    bus_id INT,
    seats_booked INT NOT NULL,
    total_amount DECIMAL(10,2) NOT NULL,
    booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'confirmed',
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (bus_id) REFERENCES buses(bus_id)
);

-- Insert sample bus data
INSERT INTO buses (bus_name, source_city, destination_city, departure_time, arrival_time, total_seats, available_seats, fare, bus_type) VALUES
('City Express', 'New York', 'Boston', '2026-05-01 08:00:00', '2026-05-01 12:00:00', 40, 40, 45.00, 'AC'),
('Luxury Coach', 'New York', 'Washington DC', '2026-05-01 09:30:00', '2026-05-01 14:30:00', 50, 50, 65.00, 'Luxury'),
('Fast Track', 'Boston', 'New York', '2026-05-01 10:00:00', '2026-05-01 14:00:00', 35, 35, 45.00, 'Semi-Luxury'),
('Midnight Rider', 'Chicago', 'Detroit', '2026-05-01 23:00:00', '2026-05-02 05:00:00', 45, 45, 55.00, 'AC');
