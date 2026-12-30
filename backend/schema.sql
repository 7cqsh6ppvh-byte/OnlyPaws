-- OnlyPaws – Schema für das aktuelle Frontend (Pfoten Brett, Anzeigen, Login)
-- Wird von db.init() ausgeführt; create_db.py baut damit die DB neu auf.

-- Ein Konto ist entweder Besitzer:in (owner) oder Betreuer:in (sitter).
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    role          TEXT NOT NULL CHECK (role IN ('owner', 'sitter')),
    name          TEXT NOT NULL,
    email         TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    city          TEXT NOT NULL,
    apikey        TEXT NOT NULL UNIQUE,   -- wird beim Login zurückgegeben, Header X-API-Key
    created_at    TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
);

-- Eine Anzeige auf dem Pfoten Brett. Name, E-Mail, Ort und Rolle kommen vom Konto.
CREATE TABLE IF NOT EXISTS listings (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id       INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    about         TEXT NOT NULL DEFAULT '',
    photo_url     TEXT,                    -- Bild als data-URL (max. 1 MB)
    -- nur Besitzer:innen: Angaben zum Tier
    pet_species   TEXT CHECK (pet_species IN ('dog', 'cat', 'other')),
    pet_age       INTEGER CHECK (pet_age >= 0),
    special_needs TEXT,
    description   TEXT,
    -- nur Betreuer:innen
    experience    TEXT,                    -- kommagetrennt, z. B. 'dog,cat'
    other_pets    INTEGER CHECK (other_pets IN (0, 1)),
    created_at    TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
);

CREATE INDEX IF NOT EXISTS idx_listings_user ON listings(user_id);
