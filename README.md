**Projekt SQL 2026/2027**  
**Podstawy Baz Danych (Bazy danych 1)**

Autorzy (Zespół 1):

- Wiktor Jabrzyk
- Jakub Kałużny
- Karol Jabłoński

---

## Struktura repozytorium

```text
ProjektSql/
├── sql/                   # Kod MS SQL Server
│   ├── 00_reset/          # Czyszczenie tabel projektu
│   ├── 01_schema/         # Schemat tabel
│   ├── 02_seed/           # Dane historyczne i bieżące (seed_data.sql)
│   ├── 03_functions/      # Funkcje
│   ├── 04_views/          # Widoki
│   ├── 05_triggers/       # Triggery
│   ├── 06_procedures/     # Procedury
│   ├── 07_indexes/        # Indeksy
│   ├── 08_security/       # Role i uprawnienia
│   └── 09_tests/          # Testy
├── scripts/               # Skrypty pomocnicze (Generowanie danych z pythona)
└── reports/               # Raporty
```