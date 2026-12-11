-- =============================================================================
-- OnlyPaws — SQLite Data Model (Schema DDL)
-- Platform for pet sitting & pet-sharing partnerships (exclusively pawed pets)
-- =============================================================================

PRAGMA foreign_keys = ON;

-- -----------------------------------------------------------------------------
-- 1. Users & Authentication
--    A user can act as a pet owner, a pet sitter, or both (pet-sharing).
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    email         TEXT    NOT NULL UNIQUE,
    password_hash TEXT    NOT NULL,
    first_name    TEXT    NOT NULL,
    last_name     TEXT    NOT NULL,
    display_name  TEXT    NOT NULL,
    avatar_url    TEXT,
    headline      TEXT,                                       -- e.g. "Erfahrener Hundesitter mit Garten"
    bio           TEXT,                                       -- "Über mich"
    is_owner      INTEGER NOT NULL DEFAULT 1 CHECK (is_owner IN (0, 1)),
    is_sitter     INTEGER NOT NULL DEFAULT 0 CHECK (is_sitter IN (0, 1)),
    city          TEXT,                                       -- e.g. "Wien"
    postal_code   TEXT,                                       -- e.g. "1070"
    district      TEXT,                                       -- e.g. "Neubau"
    ui_language   TEXT    NOT NULL DEFAULT 'de' CHECK (ui_language IN ('de', 'en')),
    dark_mode     INTEGER NOT NULL DEFAULT 0    CHECK (dark_mode IN (0, 1)),
    is_active     INTEGER NOT NULL DEFAULT 1    CHECK (is_active IN (0, 1)),
    created_at    TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
    updated_at    TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
);

-- -----------------------------------------------------------------------------
-- 2. Sitter Profiles (1:1 extension of users when is_sitter = 1)
--    Stores household details, pricing, and booking preferences.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS sitter_profiles (
    user_id                    INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    experience_years           INTEGER NOT NULL DEFAULT 0 CHECK (experience_years >= 0),
    housing_type               TEXT    CHECK (housing_type IN ('apartment', 'house', 'house_with_garden', 'farm')),
    has_own_pets               INTEGER NOT NULL DEFAULT 0 CHECK (has_own_pets IN (0, 1)),
    max_pets_at_once           INTEGER NOT NULL DEFAULT 1 CHECK (max_pets_at_once >= 1),
    timezone                   TEXT    NOT NULL DEFAULT 'Europe/Vienna',
    price_cents                INTEGER NOT NULL DEFAULT 0 CHECK (price_cents >= 0),
    price_unit                 TEXT    NOT NULL DEFAULT 'hour' CHECK (price_unit IN ('hour', 'day', 'night', 'session')),
    currency                   TEXT    NOT NULL DEFAULT 'EUR'  CHECK (length(currency) = 3),
    is_free_pet_sharing        INTEGER NOT NULL DEFAULT 0 CHECK (is_free_pet_sharing IN (0, 1)),
    offers_free_meet_and_greet INTEGER NOT NULL DEFAULT 1 CHECK (offers_free_meet_and_greet IN (0, 1)),
    min_duration_minutes       INTEGER NOT NULL DEFAULT 60 CHECK (min_duration_minutes > 0),
    buffer_minutes             INTEGER NOT NULL DEFAULT 0  CHECK (buffer_minutes >= 0),
    is_paused                  INTEGER NOT NULL DEFAULT 0  CHECK (is_paused IN (0, 1)),
    created_at                 TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
    updated_at                 TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
);

-- -----------------------------------------------------------------------------
-- 3. User Links (Portfolio, Social Media, References)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS user_links (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    label      TEXT,
    url        TEXT    NOT NULL,
    created_at TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
);

-- -----------------------------------------------------------------------------
-- 4. Languages (Spoken languages for profile display & search filtering)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS languages (
    code TEXT PRIMARY KEY CHECK (length(code) = 2),           -- ISO 639-1: 'de', 'en', ...
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS user_languages (
    user_id       INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    language_code TEXT    NOT NULL REFERENCES languages(code) ON DELETE RESTRICT,
    PRIMARY KEY (user_id, language_code)
);

-- -----------------------------------------------------------------------------
-- 5. Pet Species (Strictly enforces "only pets with paws" rule)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS pet_species (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    slug     TEXT    NOT NULL UNIQUE,                         -- e.g. 'dog', 'cat', 'rabbit'
    name_de  TEXT    NOT NULL,
    name_en  TEXT    NOT NULL,
    has_paws INTEGER NOT NULL DEFAULT 1 CHECK (has_paws = 1)  -- Only pawed pets allowed
);

-- -----------------------------------------------------------------------------
-- 6. Pets (Owned by users)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS pets (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    owner_id      INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    species_id    INTEGER NOT NULL REFERENCES pet_species(id) ON DELETE RESTRICT,
    name          TEXT    NOT NULL,
    breed         TEXT,
    birth_year    INTEGER CHECK (birth_year IS NULL OR birth_year >= 1980),
    size          TEXT    CHECK (size IN ('small', 'medium', 'large')),
    weight_kg     REAL    CHECK (weight_kg IS NULL OR weight_kg > 0),
    temperament   TEXT,
    special_needs TEXT,                                       -- Allergies, medication, diet
    is_vaccinated INTEGER NOT NULL DEFAULT 1 CHECK (is_vaccinated IN (0, 1)),
    is_neutered   INTEGER CHECK (is_neutered IS NULL OR is_neutered IN (0, 1)),
    photo_url     TEXT,
    created_at    TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
    updated_at    TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
);

-- -----------------------------------------------------------------------------
-- 7. Sitter Accepted Species & Care Services (Many-to-Many)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS sitter_accepted_species (
    sitter_id  INTEGER NOT NULL REFERENCES sitter_profiles(user_id) ON DELETE CASCADE,
    species_id INTEGER NOT NULL REFERENCES pet_species(id) ON DELETE RESTRICT,
    max_size   TEXT    CHECK (max_size IS NULL OR max_size IN ('small', 'medium', 'large')),
    PRIMARY KEY (sitter_id, species_id)
);

CREATE TABLE IF NOT EXISTS care_services (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    slug    TEXT NOT NULL UNIQUE,                             -- e.g. 'dog_walking', 'day_care', 'boarding'
    name_de TEXT NOT NULL,
    name_en TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sitter_services (
    sitter_id  INTEGER NOT NULL REFERENCES sitter_profiles(user_id) ON DELETE CASCADE,
    service_id INTEGER NOT NULL REFERENCES care_services(id) ON DELETE RESTRICT,
    PRIMARY KEY (sitter_id, service_id)
);

-- -----------------------------------------------------------------------------
-- 8. Sitter Availability (Weekly recurring grid + date-specific exceptions)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS availability_slots (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    sitter_id   INTEGER NOT NULL REFERENCES sitter_profiles(user_id) ON DELETE CASCADE,
    day_of_week INTEGER NOT NULL CHECK (day_of_week BETWEEN 0 AND 6), -- 0=Mon .. 6=Sun
    start_time  TEXT    NOT NULL,                             -- 'HH:MM' (24h)
    end_time    TEXT    NOT NULL,                             -- 'HH:MM' (24h)
    is_active   INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
    CHECK (start_time < end_time),
    UNIQUE (sitter_id, day_of_week, start_time, end_time)
);

CREATE TABLE IF NOT EXISTS availability_exceptions (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    sitter_id      INTEGER NOT NULL REFERENCES sitter_profiles(user_id) ON DELETE CASCADE,
    exception_date TEXT    NOT NULL,                          -- 'YYYY-MM-DD'
    is_available   INTEGER NOT NULL DEFAULT 0 CHECK (is_available IN (0, 1)),
    start_time     TEXT,
    end_time       TEXT,
    note           TEXT,
    CHECK (
        (start_time IS NULL AND end_time IS NULL)
        OR (start_time IS NOT NULL AND end_time IS NOT NULL AND start_time < end_time)
    )
);

-- -----------------------------------------------------------------------------
-- 9. Bookings & Booking Pets ("Anfragen verwalten" & "Betreuung buchen")
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS bookings (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    owner_id            INTEGER NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
    sitter_id           INTEGER NOT NULL REFERENCES sitter_profiles(user_id) ON DELETE RESTRICT,
    service_id          INTEGER NOT NULL REFERENCES care_services(id) ON DELETE RESTRICT,
    start_at            TEXT    NOT NULL,                     -- ISO-8601 UTC timestamp
    end_at              TEXT    NOT NULL,                     -- ISO-8601 UTC timestamp
    status              TEXT    NOT NULL DEFAULT 'pending'
                        CHECK (status IN ('pending', 'accepted', 'declined', 'cancelled', 'completed')),
    is_pet_sharing_swap INTEGER NOT NULL DEFAULT 0 CHECK (is_pet_sharing_swap IN (0, 1)),
    total_price_cents   INTEGER NOT NULL DEFAULT 0 CHECK (total_price_cents >= 0),
    currency            TEXT    NOT NULL DEFAULT 'EUR' CHECK (length(currency) = 3),
    owner_message       TEXT,
    sitter_response     TEXT,
    cancelled_by        INTEGER REFERENCES users(id) ON DELETE SET NULL,
    created_at          TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
    updated_at          TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
    CHECK (owner_id != sitter_id),
    CHECK (start_at < end_at)
);

CREATE TABLE IF NOT EXISTS booking_pets (
    booking_id INTEGER NOT NULL REFERENCES bookings(id) ON DELETE CASCADE,
    pet_id     INTEGER NOT NULL REFERENCES pets(id) ON DELETE RESTRICT,
    PRIMARY KEY (booking_id, pet_id)
);

-- -----------------------------------------------------------------------------
-- 10. Reviews (Mutual ratings after completed care)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS reviews (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id  INTEGER NOT NULL REFERENCES bookings(id) ON DELETE CASCADE,
    reviewer_id INTEGER NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
    reviewee_id INTEGER NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
    rating      INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment     TEXT,
    created_at  TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
    CHECK (reviewer_id != reviewee_id),
    UNIQUE (booking_id, reviewer_id)
);

-- =============================================================================
-- Indexes (optimized for Search/Filter, Availability, and Request Management)
-- =============================================================================
CREATE INDEX IF NOT EXISTS idx_users_location          ON users(city, postal_code) WHERE is_active = 1;
CREATE INDEX IF NOT EXISTS idx_users_is_sitter         ON users(is_sitter) WHERE is_active = 1;
CREATE INDEX IF NOT EXISTS idx_sitter_price            ON sitter_profiles(price_cents, is_free_pet_sharing) WHERE is_paused = 0;
CREATE INDEX IF NOT EXISTS idx_pets_owner              ON pets(owner_id);
CREATE INDEX IF NOT EXISTS idx_pets_species            ON pets(species_id);
CREATE INDEX IF NOT EXISTS idx_avail_slots_sitter_day  ON availability_slots(sitter_id, day_of_week) WHERE is_active = 1;
CREATE INDEX IF NOT EXISTS idx_avail_exc_sitter_date   ON availability_exceptions(sitter_id, exception_date);
CREATE INDEX IF NOT EXISTS idx_bookings_sitter_status  ON bookings(sitter_id, status, start_at);
CREATE INDEX IF NOT EXISTS idx_bookings_owner_status   ON bookings(owner_id, status, start_at);
CREATE INDEX IF NOT EXISTS idx_reviews_reviewee        ON reviews(reviewee_id);

-- =============================================================================
-- Triggers (auto-update updated_at timestamps)
-- =============================================================================
CREATE TRIGGER IF NOT EXISTS trg_users_updated_at
AFTER UPDATE ON users FOR EACH ROW
WHEN NEW.updated_at = OLD.updated_at
BEGIN
    UPDATE users SET updated_at = strftime('%Y-%m-%dT%H:%M:%SZ', 'now') WHERE id = NEW.id;
END;

CREATE TRIGGER IF NOT EXISTS trg_sitter_profiles_updated_at
AFTER UPDATE ON sitter_profiles FOR EACH ROW
WHEN NEW.updated_at = OLD.updated_at
BEGIN
    UPDATE sitter_profiles SET updated_at = strftime('%Y-%m-%dT%H:%M:%SZ', 'now') WHERE user_id = NEW.user_id;
END;

CREATE TRIGGER IF NOT EXISTS trg_pets_updated_at
AFTER UPDATE ON pets FOR EACH ROW
WHEN NEW.updated_at = OLD.updated_at
BEGIN
    UPDATE pets SET updated_at = strftime('%Y-%m-%dT%H:%M:%SZ', 'now') WHERE id = NEW.id;
END;

CREATE TRIGGER IF NOT EXISTS trg_bookings_updated_at
AFTER UPDATE ON bookings FOR EACH ROW
WHEN NEW.updated_at = OLD.updated_at
BEGIN
    UPDATE bookings SET updated_at = strftime('%Y-%m-%dT%H:%M:%SZ', 'now') WHERE id = NEW.id;
END;
