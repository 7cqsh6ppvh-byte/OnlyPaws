-- =============================================================================
-- OnlyPaws — Seed Data (Lookup tables + sample Austrian/Vienna test records)
-- =============================================================================

PRAGMA foreign_keys = ON;

-- 1. Lookup: Languages
INSERT OR IGNORE INTO languages (code, name) VALUES
    ('de', 'Deutsch'),
    ('en', 'English'),
    ('fr', 'Français'),
    ('es', 'Español'),
    ('it', 'Italiano');

-- 2. Lookup: Pawed Pet Species (Exclusively animals with paws)
INSERT OR IGNORE INTO pet_species (slug, name_de, name_en, has_paws) VALUES
    ('dog',        'Hund',           'Dog',        1),
    ('cat',        'Katze',          'Cat',        1),
    ('rabbit',     'Kaninchen',      'Rabbit',     1),
    ('guinea_pig', 'Meerschweinchen','Guinea Pig', 1),
    ('hamster',    'Hamster',        'Hamster',    1),
    ('ferret',     'Frettchen',      'Ferret',     1),
    ('chinchilla', 'Chinchilla',     'Chinchilla', 1);

-- 3. Lookup: Care Services
INSERT OR IGNORE INTO care_services (slug, name_de, name_en) VALUES
    ('dog_walking',   'Gassi gehen',         'Dog Walking'),
    ('day_care',      'Tagesbetreuung',      'Day Care'),
    ('boarding',      'Urlaubsbetreuung',    'Overnight Boarding'),
    ('drop_in_visit', 'Hausbesuch',          'Drop-in Visit'),
    ('pet_sharing',   'Pet-Sharing Tausch',  'Pet-Sharing Swap');

-- 4. Sample Users
INSERT INTO users (email, password_hash, first_name, last_name, display_name, headline, bio, is_owner, is_sitter, city, postal_code, district) VALUES
    ('elena.berger@example.at',  'hashed_pw_1', 'Elena', 'Berger', 'Elena B.',
     'Tierliebe Designerin mit ruhiger Wohnung nahe Augarten',
     'Ich bin mit Hunden und Katzen aufgewachsen und arbeite flexibel im Homeoffice.',
     1, 1, 'Wien', '1020', 'Leopoldstadt'),
    ('max.muster@example.at',    'hashed_pw_2', 'Max',   'Mustermann', 'Max M.',
     'Erfahrener Hundesitter mit eingezäuntem Garten',
     'Seit 6 Jahren betreue ich Hunde jeder Größe und gehe täglich lange Runden im Prater.',
     0, 1, 'Wien', '1030', 'Landstraße'),
    ('lisa.huber@example.at',    'hashed_pw_3', 'Lisa',  'Huber', 'Lisa H.',
     'Katzen- und Kleintierbesitzerin sucht verlässliche Partner',
     'Suche eine liebevolle Betreuung für meinen Kater Milo an Wochenenden – gerne auch gegenseitiges Pet-Sharing!',
     1, 0, 'Wien', '1070', 'Neubau');

-- 5. Sitter Profiles
INSERT INTO sitter_profiles (user_id, experience_years, housing_type, has_own_pets, max_pets_at_once, price_cents, price_unit, is_free_pet_sharing, offers_free_meet_and_greet) VALUES
    (1, 4, 'apartment',         1, 2, 0,    'day',  1, 1),
    (2, 6, 'house_with_garden', 0, 3, 2500, 'hour', 0, 1);

-- 6. User Languages
INSERT INTO user_languages (user_id, language_code) VALUES
    (1, 'de'), (1, 'en'),
    (2, 'de'), (2, 'en'),
    (3, 'de');

-- 7. User Links
INSERT INTO user_links (user_id, label, url) VALUES
    (2, 'Instagram', 'https://instagram.com/max_paws_vienna');

-- 8. Sitter Accepted Species
INSERT INTO sitter_accepted_species (sitter_id, species_id, max_size) VALUES
    (1, 1, 'medium'), -- Elena: dogs up to medium
    (1, 2, NULL),     -- Elena: cats
    (1, 3, NULL),     -- Elena: rabbits
    (2, 1, 'large'),  -- Max: dogs up to large
    (2, 2, NULL);     -- Max: cats

-- 9. Sitter Services
INSERT INTO sitter_services (sitter_id, service_id) VALUES
    (1, 2), (1, 4), (1, 5), -- Elena: day_care, drop_in_visit, pet_sharing
    (2, 1), (2, 2), (2, 3); -- Max: dog_walking, day_care, boarding

-- 10. Weekly Availability Slots
INSERT INTO availability_slots (sitter_id, day_of_week, start_time, end_time) VALUES
    (1, 4, '14:00', '20:00'), -- Elena: Fri afternoon/evening
    (1, 5, '09:00', '18:00'), -- Elena: Sat
    (2, 1, '09:00', '13:00'), -- Max: Tue morning
    (2, 2, '09:00', '13:00'), -- Max: Wed morning
    (2, 3, '13:00', '18:00'); -- Max: Thu afternoon

-- 11. Pets (Pawed pets only)
INSERT INTO pets (owner_id, species_id, name, breed, birth_year, size, weight_kg, temperament, special_needs) VALUES
    (1, 1, 'Bello', 'Beagle',            2021, 'medium', 11.5, 'Verspielt, verträglich mit anderen Hunden', NULL),
    (3, 2, 'Milo',  'Europäisch Kurzhaar', 2020, 'small',  4.8, 'Ruhig, verschmust, Wohnungskatze', 'Getreidefreies Nassfutter');

-- 12. Bookings
INSERT INTO bookings (owner_id, sitter_id, service_id, start_at, end_at, status, is_pet_sharing_swap, total_price_cents, owner_message) VALUES
    (3, 1, 5, '2026-12-19T09:00:00Z', '2026-12-19T18:00:00Z', 'pending',  1, 0,    'Hallo Elena! Hättest du am Samstag Zeit für meinen Kater Milo?'),
    (1, 2, 1, '2026-12-15T09:00:00Z', '2026-12-15T11:00:00Z', 'accepted', 0, 5000, 'Hi Max, könntest du Dienstagfrüh mit Bello eine Runde im Prater gehen?');

INSERT INTO booking_pets (booking_id, pet_id) VALUES
    (1, 2), -- Milo
    (2, 1); -- Bello

-- 13. Sample Completed Booking + Review
INSERT INTO bookings (owner_id, sitter_id, service_id, start_at, end_at, status, is_pet_sharing_swap, total_price_cents, owner_message, sitter_response) VALUES
    (1, 2, 2, '2026-12-01T09:00:00Z', '2026-12-01T17:00:00Z', 'completed', 0, 5000, 'Tagesbetreuung für Bello', 'Sehr gerne, freue mich auf Bello!');

INSERT INTO booking_pets (booking_id, pet_id) VALUES
    (3, 1);

INSERT INTO reviews (booking_id, reviewer_id, reviewee_id, rating, comment) VALUES
    (3, 1, 2, 5, 'Max war super verlässlich und Bello hat den Garten geliebt!');
