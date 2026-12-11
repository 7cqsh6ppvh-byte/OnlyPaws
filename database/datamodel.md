# OnlyPaws — SQLite Data Model

This document describes the relational SQLite database schema for **OnlyPaws**, a platform for pet sitting and reciprocal pet-sharing partnerships exclusively for **pets with paws**.

- Schema DDL: [schema.sql](file:///Users/sebastiankopf/kDrive/My%20Documents/FHs/FH%20WKW%20Wien/Software/OnlyPaws/database/schema.sql)
- Sample Seed Data: [seed.sql](file:///Users/sebastiankopf/kDrive/My%20Documents/FHs/FH%20WKW%20Wien/Software/OnlyPaws/database/seed.sql)

## Entity-Relationship Diagram

```mermaid
erDiagram
    users ||--o| sitter_profiles : "has sitter profile"
    users ||--o{ user_links : "has links"
    users ||--o{ user_languages : "speaks"
    languages ||--o{ user_languages : "referenced by"
    users ||--o{ pets : "owns"
    pet_species ||--o{ pets : "classifies"

    sitter_profiles ||--o{ sitter_accepted_species : "accepts"
    pet_species ||--o{ sitter_accepted_species : "accepted by"
    sitter_profiles ||--o{ sitter_services : "offers"
    care_services ||--o{ sitter_services : "offered by"
    sitter_profiles ||--o{ availability_slots : "weekly schedule"
    sitter_profiles ||--o{ availability_exceptions : "date overrides"

    users ||--o{ bookings : "requests (owner)"
    sitter_profiles ||--o{ bookings : "receives (sitter)"
    care_services ||--o{ bookings : "service type"
    bookings ||--o{ booking_pets : "includes"
    pets ||--o{ booking_pets : "booked in"
    bookings ||--o{ reviews : "reviewed via"
    users ||--o{ reviews : "writes / receives"
```

## Table Overview

| Table | Purpose | Maps to Wireframe / Requirement |
| :--- | :--- | :--- |
| `users` | Account credentials, basic profile, location, UI preferences (`de`/`en`, dark mode), role flags (`is_owner`, `is_sitter`) | Startseite, Profil erstellen, Header |
| `sitter_profiles` | 1:1 extension for sitters: household type, experience, pricing (`price_cents`, `price_unit`), free pet-sharing toggle, pause toggle | Profil erstellen, Verfügbarkeit einstellen |
| `user_links` | External links / social media / references | Portfolio und Links |
| `languages` / `user_languages` | Spoken languages (ISO 639-1) | Sprachen (Profil & Suche-Filter) |
| `pet_species` | Reference list of allowed species with `CHECK (has_paws = 1)` | Business rule: *exclusively pets with paws* |
| `pets` | Owner's pets (breed, size, weight, temperament, allergies/special needs, vaccination) | Pet profile for booking & matching |
| `sitter_accepted_species` | Species (and optional max size) a sitter accepts | Sitter Profil & Suche-Filter |
| `care_services` / `sitter_services` | Care types (Gassi gehen, Tagesbetreuung, Urlaubsbetreuung, Hausbesuch, Pet-Sharing) | Startseite Chips, Suche-Filter, Profil |
| `availability_slots` | Recurring weekly schedule (`day_of_week` 0–6, `start_time`, `end_time`) | Verfügbarkeit einstellen (Wochenraster) |
| `availability_exceptions` | Date-specific blocked days or extra availability | Urlaub / Ausnahmen |
| `bookings` | Care requests & confirmed sessions (`pending`, `accepted`, `declined`, `cancelled`, `completed`) | Betreuung buchen, Anfragen verwalten |
| `booking_pets` | Links one or more pets to a booking | Multi-pet support per booking |
| `reviews` | 1–5 star ratings and comments tied to a booking (one review per participant) | Trust & profile ratings |

## Key Design Decisions

1. **Dual-Role Users (Pet-Sharing Ready):** A single `users` record can have both `is_owner = 1` and `is_sitter = 1`, enabling reciprocal pet-sharing partnerships without duplicate accounts.
2. **Database-Level "Pawed Pets Only" Enforcement:** `pet_species.has_paws` has `CHECK (has_paws = 1)` and `pets.species_id` references `pet_species(id)`, guaranteeing only pawed animals can be registered.
3. **Safe Monetary Storage:** Prices are stored in integer cents (`price_cents`, `total_price_cents`) alongside a 3-letter ISO currency code (`EUR`), avoiding floating-point rounding bugs.
4. **SQLite Best Practices:**
   - Enable `PRAGMA foreign_keys = ON;` on every database connection (Python/FastAPI/SQLAlchemy).
   - Timestamps use ISO-8601 UTC strings (`YYYY-MM-DDTHH:MM:SSZ`), which sort lexicographically in SQLite.
   - `updated_at` triggers automatically keep modification timestamps in sync.
   - Partial indexes speed up active sitter search by city/postal code, price, availability, and booking status.

## Quick Local Setup

```bash
sqlite3 onlypaws.db < database/schema.sql
sqlite3 onlypaws.db < database/seed.sql
```
