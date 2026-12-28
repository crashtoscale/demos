-- OUR EXAMPLE (not BookMyShow's code). PostgreSQL 16.
SET client_min_messages = warning;
DROP TABLE IF EXISTS bookings; DROP TABLE IF EXISTS seats;
CREATE TABLE seats (
  seat_id    text PRIMARY KEY,
  status     text NOT NULL DEFAULT 'FREE',   -- FREE / HELD / BOOKED
  held_by    text,
  held_until timestamptz
);
CREATE TABLE bookings (id serial PRIMARY KEY, seat_id text, user_name text);
INSERT INTO seats (seat_id) VALUES ('A-101');
