import datetime
from pathlib import Path
from datetime import date, timedelta
import math
import random
import uuid
from collections import defaultdict

random.seed(42)

TODAY = date(2026, 12, 14)

# =============================================================================
# 1. Categories (7)
# =============================================================================
categories = [
    (1, "Krzesła biurowe", "Ergonomiczne krzesła obrotowe i stacjonarne do biur oraz sal dydaktycznych."),
    (2, "Fotele gamingowe", "Wyprofilowane fotele kubełkowe z regulacją podparcia dla stanowisk komputerowych."),
    (3, "Biurka klasyczne", "Wytrzymałe biurka biurowe i szkolne z kanałami na okablowanie."),
    (4, "Biurka gamingowe", "Nowoczesne biurka z dużym blatem, uchwytami na akcesoria i podświetleniem."),
    (5, "Stoły dydaktyczne", "Szerokie stoły konferencyjne i laboratoryjne do sal wykładowych."),
    (6, "Stojaki na projektory", "Mobilne, regulowane wózki i statywy pod projektory multimedialne."),
    (7, "Tablice interaktywne", "Wielkoformatowe tablice dotykowe i uchwyty ścienno-jezdne do sal."),
]

# =============================================================================
# 2. Parts (20) - PartType IN ('Metal', 'Tworzywo', 'Element łączący')
# =============================================================================
parts = [
    (1,  "Profil stalowy 40x40",       "Metal",           42.50),
    (2,  "Podstawa jezdna aluminiowa", "Metal",           89.00),
    (3,  "Siłownik gazowy kl. 4",      "Metal",           54.00),
    (4,  "Rama stołu malowana",        "Metal",          135.00),
    (5,  "Stelaż elektryczny biurka",  "Metal",          340.00),
    (6,  "Szyna montażowa VESA",       "Metal",           68.00),
    (7,  "Kolumna teleskopowa",        "Metal",           95.00),
    (8,  "Blat laminowany 140x70",     "Tworzywo",       165.00),
    (9,  "Blat karbonowy 160x80",      "Tworzywo",       230.00),
    (10, "Blat konferencyjny 200x90",  "Tworzywo",       290.00),
    (11, "Pianka formowana HR",        "Tworzywo",        74.00),
    (12, "Siatka mesh oddychająca",    "Tworzywo",        58.00),
    (13, "Ekran dotykowy IR 75\"",     "Tworzywo",      1850.00),
    (14, "Kółka poliuretanowe 5 szt.", "Tworzywo",        36.00),
    (15, "Zestaw śrub M8x40 (20 szt)", "Element łączący", 14.50),
    (16, "Wkręty meblowe (50 szt)",    "Element łączący", 11.00),
    (17, "Mimośrody i kołki (24 szt)", "Element łączący", 16.00),
    (18, "Płytka łącząca stalowa",     "Element łączący", 19.50),
    (19, "Przelotka kablowa ABS",      "Element łączący",  9.50),
    (20, "Zamek zaciskowy statywu",    "Element łączący", 22.00),
]
part_price = {p[0]: p[3] for p in parts}

# =============================================================================
# 3. Products (18: 16 active + 2 discontinued in 2025)
# =============================================================================
# (ProductID, ProductName, UnitPrice, ProductDescription, CategoryID, WorkHoursNeeded, TargetStockLevel, Discontinued)
products = [
    (1,  "Krzesło ErgoNet S1",         690.00,  "Ergonomiczne krzesło biurowe z przewiewnym oparciem mesh i regulacją wysokości.", 1, 1.50, 20, 0),
    (2,  "Krzesło Aula Basic",         450.00,  "Wytrzymałe krzesło dydaktyczne do pracowni komputerowych i sal wykładowych.", 1, 1.00, 24, 0),
    (3,  "Krzesło Manager Pro",       1190.00,  "Fotel biurowy z podłokietnikami 3D, podparciem lędźwiowym i aluminiową bazą.", 1, 2.25, 12, 0),
    (4,  "Fotel Apex GT",             1350.00,  "Fotel gamingowy kubełkowy z regulacją odchylenia 165 stopni i pianką HR.",      2, 2.50, 14, 0),
    (5,  "Fotel CyberSeat X",         1590.00,  "Szeroki fotel gamingowy na wzmocnionym siłowniku klasy 4 z poduszkami.",       2, 2.75, 10, 0),
    (6,  "Fotel Streamer Lite",        990.00,  "Kompaktowy fotel gamingowy do stanowisk szkoleniowych i domowych.",          2, 2.00, 15, 0),
    (7,  "Biurko Office 140",          890.00,  "Klasyczne biurko biurowe 140x70 cm z przepustami kablowymi.",                 3, 1.75, 16, 0),
    (8,  "Biurko Electric Rise",      1990.00,  "Biurko z elektryczną regulacją wysokości i pamięcią trzech pozycji.",        3, 3.00, 10, 0),
    (9,  "Biurko Compact Lab",         740.00,  "Kompaktowe biurko komputerowe do sal dydaktycznych i laboratoriów.",          3, 1.50, 18, 0),
    (10, "Biurko Arena Carbon",       1490.00,  "Biurko gamingowe 160x80 cm z blatem karbonowym i organizerem kabli.",         4, 2.50, 12, 0),
    (11, "Biurko ProPlay Dual",       2190.00,  "Stanowisko gamingowe z elektrycznym stelażem pod dwa monitory.",             4, 3.25,  8, 0),
    (12, "Stół Seminar 200",          1690.00,  "Stół dydaktyczny 200x90 cm dla 4 stanowisk komputerowych w sali.",           5, 2.50, 10, 0),
    (13, "Stół Konferencyjny Max",    2390.00,  "Duży stół wykładowo-konferencyjny z podwójnym kanałem kablowym.",            5, 3.50,  6, 0),
    (14, "Stojak Projektor Mobilny",   590.00,  "Ruchomy statyw na projektor z półką na laptopa i blokadą kółek.",            6, 1.25, 14, 0),
    (15, "Stojak Teleskopowy HD",      780.00,  "Wzmocniony wózek projekcyjny o regulowanej wysokości 95-160 cm.",            6, 1.50, 10, 0),
    (16, "Tablica SmartBoard 75",     5490.00,  "Interaktywna tablica dotykowa 75 cali na mobilnym stelażu stalowym.",        7, 4.50,  6, 0),
    # Discontinued (2025 only)
    (17, "Biurko Classic 2024",        650.00,  "Wycofany model biurka biurowego pierwszej generacji.",                       3, 1.50,  0, 1),
    (18, "Fotel Racer Old",            890.00,  "Wycofany model fotela gamingowego zastąpiony serią Apex.",                   2, 2.25,  0, 1),
]
prod_info = {p[0]: p for p in products}

# =============================================================================
# 4. NeededParts (BOM for all 18 products)
# =============================================================================
needed_parts_map = {
    1:  [(2, 1), (3, 1), (11, 1), (12, 1), (14, 1), (15, 1)],
    2:  [(1, 2), (11, 1), (12, 1), (15, 1), (16, 1)],
    3:  [(2, 1), (3, 1), (11, 2), (12, 1), (14, 1), (15, 2)],
    4:  [(1, 2), (2, 1), (3, 1), (11, 2), (14, 1), (15, 2)],
    5:  [(1, 2), (2, 1), (3, 1), (11, 3), (14, 1), (15, 2)],
    6:  [(2, 1), (3, 1), (11, 2), (14, 1), (15, 1)],
    7:  [(4, 1), (8, 1), (16, 1), (17, 1), (19, 2)],
    8:  [(5, 1), (8, 1), (15, 1), (17, 1), (19, 2)],
    9:  [(1, 3), (8, 1), (16, 1), (17, 1), (19, 1)],
    10: [(4, 1), (9, 1), (15, 1), (18, 2), (19, 2)],
    11: [(5, 1), (9, 1), (15, 2), (18, 2), (19, 3)],
    12: [(4, 2), (10, 1), (15, 2), (17, 2), (19, 2)],
    13: [(4, 2), (5, 1), (10, 1), (15, 3), (18, 4)],
    14: [(1, 2), (7, 1), (14, 1), (18, 2), (20, 2)],
    15: [(2, 1), (7, 2), (14, 1), (15, 1), (20, 3)],
    16: [(1, 4), (6, 2), (13, 1), (14, 1), (15, 3), (18, 4)],
    17: [(1, 3), (8, 1), (16, 1), (19, 1)],
    18: [(2, 1), (3, 1), (11, 2), (14, 1), (15, 1)],
}

needed_parts = []
bom_cost = {}
for pid, plist in needed_parts_map.items():
    cost = 0.0
    for part_id, qty in plist:
        needed_parts.append((part_id, pid, qty))
        cost += part_price[part_id] * qty
    bom_cost[pid] = round(cost, 2)

# =============================================================================
# 5. FactoryCapacity (4 historical & current periods)
# =============================================================================
factory_capacity = [
    (1, date(2025, 1, 1), date(2025, 6, 30),  40.00, 52.00),
    (2, date(2025, 7, 1), date(2025, 12, 31), 48.00, 56.00),
    (3, date(2026, 1, 1), date(2026, 6, 30),  56.00, 60.00),
    (4, date(2026, 7, 1), None,               64.00, 65.00),
]

def get_capacity(d: date):
    for cid, f, t, hrs, rate in factory_capacity:
        if d >= f and (t is None or d <= t):
            return cid, hrs, rate
    raise ValueError(f"No capacity for {d}")

# =============================================================================
# 6. Shippers (5)
# =============================================================================
shippers = [
    (1, "DPD Polska"),
    (2, "InPost Kurier"),
    (3, "DHL Express"),
    (4, "Raben Transport Mebli"),
    (5, "FedEx Poland"),
]

# =============================================================================
# 7. Customers (24: 12 Firma + 12 Indywidualny)
# =============================================================================
customers = [
    # 12 Firma
    (1,  "Firma", "AGH Centrum Dydaktyki",        "6750001923", "al. Mickiewicza 30, 30-059 Kraków",       "+48 12 617 20 10", "zakupy@agh-dydaktyka.pl"),
    (2,  "Firma", "LO nr 5 w Krakowie",           "6762145890", "ul. Studencka 12, 31-116 Kraków",         "+48 12 422 31 44", "sekretariat@lo5krakow.edu.pl"),
    (3,  "Firma", "CodeLab Software Sp. z o.o.",  "5252681122", "ul. Prosta 20, 00-850 Warszawa",          "+48 22 501 88 90", "office@codelab-soft.pl"),
    (4,  "Firma", "TechEdu Akademia IT",          "9452103344", "ul. Mogilska 43, 31-545 Kraków",          "+48 12 311 45 60", "biuro@techedu.pl"),
    (5,  "Firma", "Politechnika Śl. Lab",         "6310200455", "ul. Akademicka 16, 44-100 Gliwice",       "+48 32 237 15 00", "zamowienia@polsl-lab.pl"),
    (6,  "Firma", "PixelForge Studio S.A.",       "8971802211", "ul. Legnicka 55, 54-203 Wrocław",         "+48 71 780 99 12", "admin@pixelforge.pl"),
    (7,  "Firma", "Technikum Mechatroniczne",     "5213049876", "ul. Wiśniowa 56, 02-520 Warszawa",        "+48 22 849 10 20", "dyrekcja@techmech.waw.pl"),
    (8,  "Firma", "DataCraft Analytics",          "7792451109", "ul. Roosevelta 22, 60-829 Poznań",        "+48 61 620 33 11", "hr@datacraft.com.pl"),
    (9,  "Firma", "Esport Arena Kraków",          "6793189944", "ul. Kapelanka 42, 30-347 Kraków",         "+48 12 290 77 88", "kontakt@esportarena.pl"),
    (10, "Firma", "Uniwersytet Gdański WFiI",     "5840203239", "ul. Wita Stwosza 57, 80-308 Gdańsk",      "+48 58 523 20 00", "sprzet@ug-wfii.edu.pl"),
    (11, "Firma", "NetWave Consulting",           "5272894410", "al. Jerozolimskie 96, 00-807 Warszawa",   "+48 22 410 55 30", "biuro@netwave.pl"),
    (12, "Firma", "Szkoła Podstawowa nr 14",      "6781029384", "ul. Bartosza 8, 30-420 Kraków",           "+48 12 266 11 90", "administracja@sp14.krakow.pl"),
    # 12 Indywidualny (10 NULL NIP, 2 valid NIP)
    (13, "Indywidualny", "Jan Kowalski",          None,         "ul. Długa 14/5, 31-146 Kraków",           "+48 601 234 567", "jan.kowalski@gmail.com"),
    (14, "Indywidualny", "Anna Nowak",            None,         "ul. Polna 8/12, 00-625 Warszawa",         "+48 602 345 678", "anna.nowak@wp.pl"),
    (15, "Indywidualny", "Piotr Wiśniewski",      "6772348901", "ul. Słoneczna 21, 50-540 Wrocław",        "+48 603 456 789", "piotr.wisniewski@o2.pl"),
    (16, "Indywidualny", "Katarzyna Wójcik",      None,         "ul. Lipowa 3/9, 61-740 Poznań",           "+48 604 567 890", "kasia.wojcik@gmail.com"),
    (17, "Indywidualny", "Michał Kamiński",       None,         "ul. Morska 102/4, 81-225 Gdynia",         "+48 605 678 901", "michal.kaminski@onet.pl"),
    (18, "Indywidualny", "Magdalena Lewandowska", None,         "ul. Brzozowa 17, 40-170 Katowice",        "+48 606 789 012", "magda.lew@gmail.com"),
    (19, "Indywidualny", "Tomasz Zieliński",      "5261982233", "ul. Kwiatowa 45, 90-210 Łódź",            "+48 607 890 123", "tomasz.zielinski@interia.pl"),
    (20, "Indywidualny", "Aleksandra Szymańska",  None,         "ul. Parkowa 6/2, 35-032 Rzeszów",         "+48 608 901 234", "ola.szymanska@gmail.com"),
    (21, "Indywidualny", "Paweł Woźniak",         None,         "ul. Ogrodowa 11, 20-075 Lublin",          "+48 609 012 345", "pawel.wozniak@proton.me"),
    (22, "Indywidualny", "Natalia Dąbrowska",     None,         "ul. Krótka 2/8, 70-420 Szczecin",         "+48 610 123 456", "natalia.dabrowska@gmail.com"),
    (23, "Indywidualny", "Krzysztof Kozłowski",   None,         "ul. Leśna 29, 15-110 Białystok",          "+48 611 234 567", "krzysztof.kozlowski@wp.pl"),
    (24, "Indywidualny", "Zofia Jankowska",       None,         "ul. Szeroka 19/3, 87-100 Toruń",          "+48 612 345 678", "zofia.jankowska@gmail.com"),
]
cust_type = {c[0]: c[1] for c in customers}

# =============================================================================
# 8. Orders & OrderDetails (~165 orders spanning 2025-01 .. 2026-12-14)
# =============================================================================
orders = []
order_details = []
payments = []

def random_discount(is_company: bool):
    if is_company:
        return random.choices([0.00, 0.05, 0.08, 0.10, 0.15, 0.20], weights=[15, 25, 20, 25, 10, 5])[0]
    return random.choices([0.00, 0.05, 0.10], weights=[65, 25, 10])[0]

order_id_counter = 1

def add_order(cust_id, shipper_id, discount, order_dt, req_dt, shipped_dt, status, items_spec):
    global order_id_counter
    oid = order_id_counter
    order_id_counter += 1
    orders.append((oid, cust_id, shipper_id, round(discount, 2), order_dt, req_dt, shipped_dt, status))
    total = 0.0
    for pid, qty in items_spec:
        base_price = prod_info[pid][2]
        unit_price = round(base_price * 0.95, 2) if order_dt.year == 2025 else base_price
        order_details.append((oid, pid, qty, unit_price))
        total += unit_price * qty
    return oid, round(total * (1.0 - discount), 2)

# Generate 110 'Zrealizowane' orders across all 24 months (2025-01 .. 2026-12)
month_counts = [
    (2025, 1, 4), (2025, 2, 4), (2025, 3, 4), (2025, 4, 4), (2025, 5, 4), (2025, 6, 4),
    (2025, 7, 4), (2025, 8, 4), (2025, 9, 5), (2025, 10, 5), (2025, 11, 5), (2025, 12, 5),
    (2026, 1, 4), (2026, 2, 4), (2026, 3, 4), (2026, 4, 4), (2026, 5, 5), (2026, 6, 5),
    (2026, 7, 4), (2026, 8, 4), (2026, 9, 5), (2026, 10, 6), (2026, 11, 7), (2026, 12, 6),
]

for yr, mo, cnt in month_counts:
    for idx in range(cnt):
        max_day = 10 if (yr == 2026 and mo == 12) else 24
        day = random.randint(2, max_day)
        odt = date(yr, mo, day)
        lead = random.randint(4, 14)
        req_dt = odt + timedelta(days=lead)
        ship_offset = random.randint(2, lead)
        if yr == 2026 and mo == 12:
            ship_offset = min(ship_offset, (TODAY - odt).days - 1)
            ship_offset = max(1, ship_offset)
        ship_dt = odt + timedelta(days=ship_offset)
        cid = random.randint(1, 24)
        sid = random.randint(1, 5)
        disc = random_discount(cust_type[cid] == "Firma")
        if yr == 2025:
            pool = list(range(1, 19))
            # ensure discontinued products 17 and 18 appear often in 2025
            n_items = random.randint(2, 4)
            chosen = random.sample(pool, n_items)
            if idx == 0 and yr == 2025 and mo % 2 == 1 and 17 not in chosen:
                chosen[0] = 17
            if idx == 1 and yr == 2025 and mo % 2 == 0 and 18 not in chosen:
                chosen[0] = 18
        else:
            pool = list(range(1, 17))
            n_items = random.randint(2, 4)
            chosen = random.sample(pool, n_items)
        items = [(pid, random.randint(1, 6 if cust_type[cid] == "Firma" else 3)) for pid in chosen]
        add_order(cid, sid, disc, odt, req_dt, ship_dt, "Zrealizowane", items)

# 12 'Wysłane' (early Dec 2026)
for i in range(12):
    odt = date(2026, 12, random.randint(1, 7))
    req_dt = odt + timedelta(days=random.randint(8, 15))
    ship_dt = date(2026, 12, random.randint(max(odt.day + 1, 8), 13))
    cid = random.randint(1, 24)
    sid = random.randint(1, 5)
    disc = random_discount(cust_type[cid] == "Firma")
    chosen = random.sample(range(1, 17), random.randint(2, 3))
    items = [(pid, random.randint(1, 5 if cust_type[cid] == "Firma" else 2)) for pid in chosen]
    add_order(cid, sid, disc, odt, req_dt, ship_dt, "Wysłane", items)

# 6 'Gotowe do wysyłki' (Dec 2026)
for i in range(6):
    odt = date(2026, 12, random.randint(3, 8))
    req_dt = date(2026, 12, random.randint(15, 22))
    cid = random.randint(1, 24)
    sid = random.randint(1, 5)
    disc = random_discount(cust_type[cid] == "Firma")
    chosen = random.sample(range(1, 17), random.randint(2, 3))
    items = [(pid, random.randint(2, 6 if cust_type[cid] == "Firma" else 3)) for pid in chosen]
    add_order(cid, sid, disc, odt, req_dt, None, "Gotowe do wysyłki", items)

# 12 'W produkcji' (Dec 2026) - include large quantities to force multi-day splits, N:M splits & active Awaria
w_prod_ids = []
for i in range(12):
    odt = date(2026, 12, random.randint(5, 11))
    req_dt = date(2026, 12, random.randint(20, 30)) if i < 8 else date(2027, 1, random.randint(3, 12))
    # First 2 W produkcji orders are unpaid Firma orders!
    cid = (i + 1) if i < 2 else random.randint(1, 24)
    sid = random.randint(1, 5)
    disc = random_discount(cust_type[cid] == "Firma")
    chosen = random.sample(range(1, 17), random.randint(2, 3))
    items = [(pid, random.randint(3, 8 if cust_type[cid] == "Firma" else 4)) for pid in chosen]
    oid, _ = add_order(cid, sid, disc, odt, req_dt, None, "W produkcji", items)
    w_prod_ids.append(oid)

# 7 'Opłacone' (Dec 2026 - scheduled in future >= 2026-12-15)
for i in range(7):
    odt = date(2026, 12, random.randint(10, 14))
    req_dt = date(2026, 12, random.randint(22, 30)) if i < 4 else date(2027, 1, random.randint(4, 15))
    cid = random.randint(1, 24)
    sid = random.randint(1, 5)
    disc = random_discount(cust_type[cid] == "Firma")
    chosen = random.sample(range(1, 17), random.randint(2, 3))
    items = [(pid, random.randint(2, 6 if cust_type[cid] == "Firma" else 3)) for pid in chosen]
    add_order(cid, sid, disc, odt, req_dt, None, "Opłacone", items)

# 6 'Do opłacenia' (Dec 2026 - 3 Firma + 3 Indywidualny)
for i in range(6):
    odt = date(2026, 12, random.randint(11, 14))
    req_dt = date(2026, 12, random.randint(24, 31)) if i < 3 else date(2027, 1, random.randint(5, 14))
    cid = random.randint(1, 12) if i < 3 else random.randint(13, 24)
    sid = random.randint(1, 5)
    disc = random_discount(cust_type[cid] == "Firma")
    chosen = random.sample(range(1, 17), random.randint(1, 3))
    items = [(pid, random.randint(1, 4)) for pid in chosen]
    add_order(cid, sid, disc, odt, req_dt, None, "Do opłacenia", items)

# 4 'Nowe' (Dec 2026)
for i in range(4):
    odt = date(2026, 12, random.randint(13, 14))
    req_dt = date(2026, 12, random.randint(27, 31))
    cid = random.randint(1, 24)
    sid = random.randint(1, 5)
    disc = random_discount(cust_type[cid] == "Firma")
    chosen = random.sample(range(1, 17), random.randint(1, 2))
    items = [(pid, random.randint(1, 3)) for pid in chosen]
    add_order(cid, sid, disc, odt, req_dt, None, "Nowe", items)

# 8 'Anulowane' (spread across 2025-2026)
cancel_dates = [
    date(2025, 3, 14), date(2025, 7, 19), date(2025, 11, 6),
    date(2026, 2, 18), date(2026, 6, 9), date(2026, 9, 22),
    date(2026, 11, 28), date(2026, 12, 6),
]
for i, odt in enumerate(cancel_dates):
    req_dt = odt + timedelta(days=random.randint(7, 14))
    cid = random.randint(1, 24)
    sid = random.randint(1, 5)
    disc = random_discount(cust_type[cid] == "Firma")
    pool = range(1, 19) if odt.year == 2025 else range(1, 17)
    chosen = random.sample(list(pool), random.randint(1, 3))
    items = [(pid, random.randint(1, 4)) for pid in chosen]
    add_order(cid, sid, disc, odt, req_dt, None, "Anulowane", items)

# Map order helpers
order_by_id = {o[0]: o for o in orders}
details_by_order = defaultdict(list)
for od in order_details:
    details_by_order[od[0]].append(od)

# =============================================================================
# 9. Payments
# =============================================================================
payment_methods = ["Przelew", "BLIK", "Karta", "Gotówka"]
pay_uuid_counter = 1

def next_uuid():
    global pay_uuid_counter
    u = uuid.uuid5(uuid.NAMESPACE_DNS, f"projektsql-raport3-payment-{pay_uuid_counter}")
    pay_uuid_counter += 1
    return str(u).upper()

for o in orders:
    oid, cid, sid, disc, odt, req_dt, ship_dt, status = o
    gross = sum(od[2] * od[3] for od in details_by_order[oid])
    net = round(gross * (1.0 - disc), 2)
    is_paid_w_prod = (status == "W produkcji" and oid not in w_prod_ids[:2])
    if status in ("Zrealizowane", "Wysłane", "Gotowe do wysyłki", "Opłacone") or is_paid_w_prod:
        # 12% of orders split into 2 installments
        if oid % 9 == 0 and net >= 200.0:
            part1 = round(net * 0.40, 2)
            part2 = round(net - part1, 2)
            pdate1 = odt
            pdate2 = min(TODAY, odt + timedelta(days=1))
            if ship_dt and pdate2 > ship_dt:
                pdate2 = ship_dt
            m1 = "Przelew" if cust_type[cid] == "Firma" else random.choice(payment_methods)
            m2 = "Przelew" if cust_type[cid] == "Firma" else random.choice(payment_methods)
            payments.append((next_uuid(), oid, part1, m1, pdate1))
            payments.append((next_uuid(), oid, part2, m2, pdate2))
        else:
            pdate = min(TODAY, odt + timedelta(days=random.randint(0, 1)))
            if ship_dt and pdate > ship_dt:
                pdate = ship_dt
            m = "Przelew" if cust_type[cid] == "Firma" else random.choice(payment_methods)
            payments.append((next_uuid(), oid, net, m, pdate))
    elif status == "Do opłacenia" and oid % 2 == 0:
        # Pending payment awaiting confirmation
        payments.append((next_uuid(), oid, net, None, None))

# =============================================================================
# 10. PlannedProduction & ProductionAllocation Scheduler
# =============================================================================
# Daily hours usage across the entire factory
used_hours_by_day = defaultdict(float)
# (product_id, day) -> list of [order_id_or_None, qty, status]
daily_batches = defaultdict(list)

def available_qty_on_day(pid: int, d: date) -> int:
    _, daily_cap, _ = get_capacity(d)
    wh = prod_info[pid][5]
    rem_hrs = daily_cap - used_hours_by_day[d]
    if rem_hrs + 1e-9 < wh:
        return 0
    return int((rem_hrs + 1e-9) // wh)

def schedule_chunk(pid: int, d: date, qty: int, order_id, status: str):
    if qty <= 0:
        return
    wh = prod_info[pid][5]
    _, daily_cap, _ = get_capacity(d)
    assert used_hours_by_day[d] + qty * wh <= daily_cap + 1e-9, f"Capacity overflow on {d}"
    used_hours_by_day[d] += qty * wh
    daily_batches[(pid, d)].append([order_id, qty, status])

def schedule_across_days(pid: int, start_day: date, end_day: date, qty: int, order_id, status_fn):
    """Schedules `qty` units between start_day and end_day (inclusive), spreading across days as needed."""
    remaining = qty
    d = start_day
    while remaining > 0 and d <= end_day:
        cap_qty = available_qty_on_day(pid, d)
        if cap_qty > 0:
            take = min(remaining, cap_qty)
            st = status_fn(d)
            schedule_chunk(pid, d, take, order_id, st)
            remaining -= take
        d += timedelta(days=1)
    return remaining

# Step A: Pre-seed regular historical warehouse production across 2025-01..2026-12-13
# so stock exists on every month and creates natural N:M batch sharing with orders.
# Reserve 2025-01-02..2025-01-05 early baseline stock so Jan 2025 orders never hit negative stock.
for pid in range(1, 19):
    qty_init = 6 if pid <= 16 else 1
    rem = schedule_across_days(pid, date(2025, 1, 2), date(2025, 1, 10), qty_init, None, lambda d: "Wyprodukowane")
    assert rem == 0, f"Could not place initial stock for {pid}"

# Track active allocated quantity per (order_id, product_id) for non-cancelled orders
active_alloc_for_od = defaultdict(int)

# Step B: Schedule order-driven production & deliberate Awaria + multi-day + N:M splits
historical_failure_count = 0
active_failure_count = 0

# Helper to find production window
for o in orders:
    oid, cid, sid, disc, odt, req_dt, ship_dt, status = o
    for _, pid, od_qty, _ in details_by_order[oid]:
        if status in ("Zrealizowane", "Wysłane", "Gotowe do wysyłki"):
            finish_limit = (ship_dt - timedelta(days=1)) if ship_dt else date(2026, 12, 13)
            if finish_limit < odt:
                finish_limit = odt
            # ~25% of order details fulfilled partially or fully from stock!
            if (oid + pid) % 4 == 0:
                if od_qty >= 3:
                    prod_qty = od_qty - 1
                else:
                    prod_qty = 0
            else:
                prod_qty = od_qty

            if prod_qty > 0:
                # Inject historical Awaria for ~12% of items (when there's >= 2 days before finish_limit)
                if (oid + pid) % 9 == 0 and (finish_limit - odt).days >= 2 and historical_failure_count < 26:
                    fail_qty = 1
                    fail_day = odt + timedelta(days=1)
                    if available_qty_on_day(pid, fail_day) >= fail_qty:
                        schedule_chunk(pid, fail_day, fail_qty, oid, "Awaria")
                        historical_failure_count += 1
                        # Replacement on next days before finish_limit
                        rem = schedule_across_days(pid, fail_day + timedelta(days=1), finish_limit, prod_qty, oid, lambda d: "Wyprodukowane")
                        if rem > 0:
                            rem = schedule_across_days(pid, odt, finish_limit, rem, oid, lambda d: "Wyprodukowane")
                        active_alloc_for_od[(oid, pid)] += (prod_qty - rem)
                    else:
                        rem = schedule_across_days(pid, odt, finish_limit, prod_qty, oid, lambda d: "Wyprodukowane")
                        active_alloc_for_od[(oid, pid)] += (prod_qty - rem)
                else:
                    rem = schedule_across_days(pid, odt, finish_limit, prod_qty, oid, lambda d: "Wyprodukowane")
                    if rem > 0:
                        # Try earlier days up to 3 days before odt if tight
                        rem = schedule_across_days(pid, max(date(2025, 1, 2), odt - timedelta(days=3)), finish_limit, rem, oid, lambda d: "Wyprodukowane")
                    active_alloc_for_od[(oid, pid)] += (prod_qty - rem)

        elif status == "W produkcji":
            # Mix of Wyprodukowane (<= Dec 13), W realizacji (Dec 14), Zaplanowane (>= Dec 15)
            # Plus deliberate active Awaria on Dec 12..14 for first 3 W produkcji orders
            prod_qty = od_qty
            if oid in w_prod_ids[:3] and active_failure_count < 5 and pid == details_by_order[oid][0][1]:
                fail_qty = min(2, prod_qty)
                fail_day = date(2026, 12, 13)
                ok_qty = prod_qty - fail_qty
                if available_qty_on_day(pid, fail_day) >= fail_qty:
                    schedule_chunk(pid, fail_day, fail_qty, oid, "Awaria")
                    active_failure_count += 1
                    # Put ok_qty on Dec 12..16 (partially Wyprodukowane, W realizacji, Zaplanowane)
                    if ok_qty > 0:
                        rem = schedule_across_days(
                            pid, date(2026, 12, 12), date(2026, 12, 22), ok_qty, oid,
                            lambda d: "Wyprodukowane" if d < TODAY else ("W realizacji" if d == TODAY else "Zaplanowane")
                        )
                        active_alloc_for_od[(oid, pid)] += (ok_qty - rem)
                    # For the 3rd failing order, already schedule 1 replacement unit in future
                    if oid == w_prod_ids[2]:
                        rem_rep = schedule_across_days(pid, date(2026, 12, 16), date(2026, 12, 24), fail_qty, oid, lambda d: "Zaplanowane")
                        active_alloc_for_od[(oid, pid)] += (fail_qty - rem_rep)
                else:
                    rem = schedule_across_days(
                        pid, date(2026, 12, 12), date(2026, 12, 22), prod_qty, oid,
                        lambda d: "Wyprodukowane" if d < TODAY else ("W realizacji" if d == TODAY else "Zaplanowane")
                    )
                    active_alloc_for_od[(oid, pid)] += (prod_qty - rem)
            else:
                start_d = max(odt, date(2026, 12, 12))
                rem = schedule_across_days(
                    pid, start_d, date(2026, 12, 26), prod_qty, oid,
                    lambda d: "Wyprodukowane" if d < TODAY else ("W realizacji" if d == TODAY else "Zaplanowane")
                )
                active_alloc_for_od[(oid, pid)] += (prod_qty - rem)

        elif status == "Opłacone":
            # Future planned allocations >= 2026-12-15
            rem = schedule_across_days(pid, date(2026, 12, 15), date(2027, 1, 10), od_qty, oid, lambda d: "Zaplanowane")
            active_alloc_for_od[(oid, pid)] += (od_qty - rem)

        elif status == "Do opłacenia" and cust_type[cid] == "Firma":
            # Firms can have planned reservation even before payment
            rem = schedule_across_days(pid, date(2026, 12, 18), date(2027, 1, 14), od_qty, oid, lambda d: "Zaplanowane")
            active_alloc_for_od[(oid, pid)] += (od_qty - rem)

        elif status == "Anulowane" and oid % 2 == 0:
            # Half of cancelled orders show cancelled allocations
            rem = schedule_across_days(pid, odt, min(TODAY, odt + timedelta(days=5)), min(2, od_qty), oid, lambda d: "Anulowane")

# Step C: Add extra historical & current Awaria on warehouse batches so failure stats are rich
for d_fail, pid_fail in [
    (date(2025, 4, 15), 4),
    (date(2025, 8, 21), 8),
    (date(2025, 11, 12), 16),
    (date(2026, 3, 19), 10),
    (date(2026, 7, 23), 13),
    (date(2026, 10, 14), 5),
    (date(2026, 12, 12), 7),
    (date(2026, 12, 14), 11),
]:
    if available_qty_on_day(pid_fail, d_fail) >= 1:
        schedule_chunk(pid_fail, d_fail, 1, None, "Awaria")

# Step D: Guarantee deliberate N:M sharing & partial same-day Awaria across PlannedProduction rows
nm_added = 0
partial_fail_added = 0
for (pid, d), chunks in sorted(daily_batches.items(), key=lambda kv: kv[0][1]):
    if len(chunks) == 1 and chunks[0][0] is not None and chunks[0][2] == "Wyprodukowane" and d < TODAY:
        if partial_fail_added < 10 and (pid + d.day) % 7 == 0 and available_qty_on_day(pid, d) >= 1:
            schedule_chunk(pid, d, 1, None, "Awaria")
            partial_fail_added += 1
        elif nm_added < 30 and available_qty_on_day(pid, d) >= 1:
            schedule_chunk(pid, d, 1, None, "Wyprodukowane")
            nm_added += 1

# Step E: Balance warehouse production ('Wyprodukowane' <= 2026-12-13) so dynamic FreeStock matches TargetStockLevel profiles!
consumed_from_stock = defaultdict(int)
for o in orders:
    oid, _, _, _, _, _, _, status = o
    if status == "Anulowane":
        continue
    for _, pid, od_qty, _ in details_by_order[oid]:
        shortfall = od_qty - active_alloc_for_od[(oid, pid)]
        assert shortfall >= 0, f"Over-allocated order {oid}, product {pid}"
        consumed_from_stock[pid] += shortfall

produced_warehouse = defaultdict(int)
for (pid, d), chunks in daily_batches.items():
    for order_id, qty, st in chunks:
        if order_id is None and st == "Wyprodukowane":
            produced_warehouse[pid] += qty

# Desired final FreeStock on 2026-12-14:
# - Products 1..10: >= TargetStockLevel (Target + 2..8)
# - Products 11..16: low stock (2 .. Target - 2)
# - Products 17..18 (Discontinued): 0
for pid in range(1, 19):
    target = prod_info[pid][6]
    if pid <= 10:
        desired_free = target + 2 + (pid % 6)
    elif pid <= 16:
        desired_free = max(2, target - 3 - (pid % 3))
    else:
        desired_free = 0

    needed_wh = consumed_from_stock[pid] + desired_free - produced_warehouse[pid]
    if needed_wh > 0:
        # Spread warehouse batches evenly over 2025-02..2026-12-13 (or 2025 only for discontinued)
        end_limit = date(2025, 12, 20) if pid >= 17 else date(2026, 12, 13)
        start_d = date(2025, 2, 1)
        total_span = (end_limit - start_d).days
        step_days = max(3, total_span // max(1, (needed_wh // 2)))
        cur_d = start_d + timedelta(days=pid % 5)
        while needed_wh > 0:
            if cur_d > end_limit:
                # fallback dense scan across all allowed dates
                rem = schedule_across_days(pid, date(2025, 1, 15), end_limit, needed_wh, None, lambda d: "Wyprodukowane")
                assert rem == 0, f"Cannot balance warehouse for product {pid}, remaining {rem}"
                needed_wh = 0
                break
            cap_qty = available_qty_on_day(pid, cur_d)
            if cap_qty > 0:
                take = min(needed_wh, max(1, min(cap_qty, 3)))
                schedule_chunk(pid, cur_d, take, None, "Wyprodukowane")
                needed_wh -= take
            cur_d += timedelta(days=step_days)

# Also schedule future warehouse replenishment for low-stock products 11..16 on 2026-12-14..2026-12-28
for idx, pid in enumerate(range(11, 17)):
    st_fn = (lambda d: "W realizacji" if d == TODAY else "Zaplanowane")
    schedule_across_days(pid, TODAY + timedelta(days=(idx % 3)), date(2026, 12, 28), 4, None, st_fn)

# =============================================================================
# 11. Materialize PlannedProduction & ProductionAllocation rows
# =============================================================================
planned_production = []
production_allocation = []

prod_id_seq = 1
alloc_id_seq = 1

for (pid, d) in sorted(daily_batches.keys(), key=lambda x: (x[1], x[0])):
    chunks = daily_batches[(pid, d)]
    # Merge identical (order_id, status) chunks within the same (pid, d) for cleanliness
    merged = defaultdict(int)
    for order_id, qty, st in chunks:
        merged[(order_id, st)] += qty

    total_day_qty = sum(merged.values())
    if total_day_qty <= 0:
        continue
    cap_id, _, hourly_rate = get_capacity(d)
    unit_cost = bom_cost[pid] + prod_info[pid][5] * hourly_rate
    total_cost = round(total_day_qty * unit_cost, 2)

    cur_prod_id = prod_id_seq
    prod_id_seq += 1
    planned_production.append((cur_prod_id, pid, cap_id, total_day_qty, total_cost, d))

    # Deterministic order: order allocations first, then warehouse
    for (order_id, st) in sorted(merged.keys(), key=lambda k: (k[0] is None, k[0] or 0, k[1])):
        qty = merged[(order_id, st)]
        production_allocation.append((alloc_id_seq, cur_prod_id, order_id, pid, qty, st))
        alloc_id_seq += 1

# =============================================================================
# 12. Strict length & domain assertions before writing SQL
# =============================================================================
for cid, cname, cdesc in categories:
    assert len(cname) <= 30 and len(cdesc) <= 255
for pid, pname, ptype, pprice in parts:
    assert len(pname) <= 30 and len(ptype) <= 20 and ptype in ("Metal", "Tworzywo", "Element łączący") and pprice > 0
for pid, pname, pprice, pdesc, cid, wh, tsl, disc in products:
    assert len(pname) <= 30 and len(pdesc) <= 255 and pprice > 0 and wh > 0 and tsl >= 0
for cid, ctype, cname, nip, addr, phone, email in customers:
    assert len(ctype) <= 15 and len(cname) <= 30 and len(addr) <= 50 and len(phone) <= 20 and len(email) <= 50
    if ctype == "Firma":
        assert nip is not None and len(nip) == 10 and nip.isdigit()
    elif nip is not None:
        assert len(nip) == 10 and nip.isdigit()
for sid, sname in shippers:
    assert len(sname) <= 30
for o in orders:
    assert 0 <= o[3] < 1
    assert o[5] >= o[4]
    assert o[6] is None or o[6] >= o[4]

# =============================================================================
# 13. Emit T-SQL script (batched <= 200 rows per INSERT)
# =============================================================================
def sql_val(v):
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return "1" if v else "0"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        return f"{v:.2f}"
    if isinstance(v, date):
        return f"'{v.isoformat()}'"
    if isinstance(v, str):
        escaped = v.replace("'", "''")
        return f"N'{escaped}'"
    raise TypeError(f"Unsupported type: {type(v)}")

def sql_uuid(v):
    return f"'{v}'"

def emit_inserts(lines, table, cols, rows, uuid_cols=()):
    col_str = ", ".join(cols)
    batch_size = 200
    for i in range(0, len(rows), batch_size):
        batch = rows[i:i + batch_size]
        lines.append(f"INSERT INTO {table} ({col_str}) VALUES")
        row_strs = []
        for r in batch:
            vals = []
            for idx, val in enumerate(r):
                if idx in uuid_cols:
                    vals.append(sql_uuid(val))
                else:
                    vals.append(sql_val(val))
            row_strs.append("    (" + ", ".join(vals) + ")")
        lines.append(",\n".join(row_strs) + ";")
        lines.append("")

lines = [
    "-- =============================================================================",
    "-- Plik: seed_data.sql (dane historyczne i bieżące na dzień 2026-12-14)",
    "-- Generator: deterministyczny skrypt Python (random.seed(42))",
    "-- Silnik docelowy: MS SQL Server",
    "-- =============================================================================",
    "",
    "SET NOCOUNT ON;",
    "SET XACT_ABORT ON;",
    "GO",
    "",
    "BEGIN TRANSACTION;",
    "",
    "-- Czyszczenie istniejących danych (kolejność od tabel podrzędnych do nadrzędnych)",
    "DELETE FROM ProductionAllocation;",
    "DELETE FROM PlannedProduction;",
    "DELETE FROM Payments;",
    "DELETE FROM OrderDetails;",
    "DELETE FROM Orders;",
    "DELETE FROM Customers;",
    "DELETE FROM Shippers;",
    "DELETE FROM FactoryCapacity;",
    "DELETE FROM NeededParts;",
    "DELETE FROM Products;",
    "DELETE FROM Parts;",
    "DELETE FROM Categories;",
    "",
]

emit_inserts(lines, "Categories", ["CategoryID", "CategoryName", "CategoryDescription"], categories)
emit_inserts(lines, "Parts", ["PartID", "PartName", "PartType", "UnitPrice"], parts)
emit_inserts(lines, "Products", ["ProductID", "ProductName", "UnitPrice", "ProductDescription", "CategoryID", "WorkHoursNeeded", "TargetStockLevel", "Discontinued"], products)
emit_inserts(lines, "NeededParts", ["PartID", "ProductID", "Quantity"], needed_parts)
emit_inserts(lines, "FactoryCapacity", ["CapacityID", "EffectiveFrom", "EffectiveTo", "DailyWorkHours", "HourlyLaborRate"], factory_capacity)
emit_inserts(lines, "Shippers", ["ShipperID", "CompanyName"], shippers)
emit_inserts(lines, "Customers", ["CustomerID", "CustomerType", "CustomerName", "NIP", "Address", "PhoneNumber", "Email"], customers)
emit_inserts(lines, "Orders", ["OrderID", "CustomerID", "ShipperID", "Discount", "OrderDate", "RequiredDate", "ShippedDate", "OrderStatus"], orders)
emit_inserts(lines, "OrderDetails", ["OrderID", "ProductID", "Quantity", "UnitPrice"], order_details)
emit_inserts(lines, "Payments", ["PaymentID", "OrderID", "Amount", "PaymentMethod", "PaymentDate"], payments, uuid_cols=(0,))
emit_inserts(lines, "PlannedProduction", ["ProductionID", "ProductID", "CapacityID", "Quantity", "ProductionCost", "ProductionDate"], planned_production)
emit_inserts(lines, "ProductionAllocation", ["AllocationID", "ProductionID", "OrderID", "ProductID", "Quantity", "Status"], production_allocation)

lines.append("COMMIT TRANSACTION;")
lines.append("GO")
lines.append("")

out_path = r"Raports\Raport3\sql/02_seed/seed_data.sql"
with open(out_path, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

counts = {
    "Categories": len(categories),
    "Parts": len(parts),
    "Products": len(products),
    "NeededParts": len(needed_parts),
    "FactoryCapacity": len(factory_capacity),
    "Shippers": len(shippers),
    "Customers": len(customers),
    "Orders": len(orders),
    "OrderDetails": len(order_details),
    "Payments": len(payments),
    "PlannedProduction": len(planned_production),
    "ProductionAllocation": len(production_allocation),
}
print("Generated:", out_path)
for k, v in counts.items():
    print(f"  {k:22s}: {v}")
print(f"  TOTAL                 : {sum(counts.values())}")
