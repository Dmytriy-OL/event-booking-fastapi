-- Event Booking System - Seed Data
-- PostgreSQL 15+

CREATE TABLE IF NOT EXISTS events (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    date TIMESTAMP WITH TIME ZONE NOT NULL,
    venue VARCHAR(255) NOT NULL,
    max_capacity INTEGER NOT NULL,
    ticket_price DECIMAL(10, 2) NOT NULL,
    status VARCHAR(20) DEFAULT 'active',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    phone VARCHAR(50),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS bookings (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    event_id INTEGER REFERENCES events(id),
    quantity INTEGER NOT NULL,
    total_price DECIMAL(10, 2) NOT NULL,
    booking_ref VARCHAR(50) UNIQUE NOT NULL,
    status VARCHAR(20) DEFAULT 'confirmed',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============================================
-- EVENTS
-- ============================================

INSERT INTO events (id, title, description, date, venue, max_capacity, ticket_price, status) VALUES
(1, 'Tech Conference 2026', 'Annual technology conference featuring industry leaders', '2026-06-15 10:00:00+03', 'Kyiv Expo Center', 200, 50.00, 'active'),
(2, 'Jazz Night', 'Evening of smooth jazz with local artists', '2026-04-20 19:00:00+03', 'Caribbean Club', 80, 35.00, 'active'),
(3, 'Startup Pitch Day', 'Watch 20 startups pitch their ideas to investors', '2025-11-10 14:00:00+03', 'Unit City', 150, 25.00, 'active'),
(4, 'Blockchain Summit', 'Deep dive into Web3 and decentralized technologies', '2026-09-05 09:00:00+03', 'NSC Olympiyskiy', 0, 75.00, 'active'),
(5, 'UX Design Workshop', 'Hands-on workshop on modern UX practices', '2026-05-22 11:00:00+03', 'Creative Quarter', 40, 15.00, 'active'),
(6, 'New Year Concert', 'Celebrate New Year with live orchestra', '2025-12-31 20:00:00+03', 'Palats Ukraina', 500, 120.00, 'inactive');

-- ============================================
-- USERS
-- ============================================

INSERT INTO users (id, email, name, phone) VALUES
(1, 'olena@example.com', 'Olena Kovalenko', '+380501234567'),
(2, 'dmytro@example.com', 'Dmytro Shevchenko', '+380671234567'),
(3, 'anna@example.com', 'Anna Melnyk', '+380931234567'),
(4, 'ivan@example.com', 'Ivan Bondarenko', NULL),
(5, 'maria@example.com', 'Maria Lysenko', '+380661234567');

-- ============================================
-- EXISTING BOOKINGS
-- ============================================

INSERT INTO bookings (id, user_id, event_id, quantity, total_price, booking_ref, status) VALUES
(1, 1, 1, 2, 100.00, 'ref00001a', 'confirmed'),
(2, 2, 1, 3, 150.00, 'ref00002b', 'confirmed'),
(3, 3, 1, 1, 50.00,  'ref00003c', 'cancelled'),
(4, 1, 2, 2, 70.00,  'ref00004d', 'confirmed'),
(5, 4, 1, 4, 200.00, 'ref00005e', 'confirmed'),
(6, 2, 3, 2, 50.00,  'ref00006f', 'confirmed'),
(7, 5, 2, 3, 105.00, 'ref00007g', 'confirmed'),
(8, 3, 4, 1, 75.00,  'ref00008h', 'confirmed');

-- Reset sequences
SELECT setval('events_id_seq', (SELECT MAX(id) FROM events));
SELECT setval('users_id_seq', (SELECT MAX(id) FROM users));
SELECT setval('bookings_id_seq', (SELECT MAX(id) FROM bookings));
