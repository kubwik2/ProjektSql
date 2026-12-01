# Podstawy baz danych

dzień i godz zajęć: 16:45

nr zespołu: 1

**Autorzy:** Wiktor Jabrzyk WJ, Jakub Kałużny JK, Karol Jabłoński KJ

link do repozytorium git: [github.com/kubwik2/ProjektSql](https://github.com/kubwik2/ProjektSql)

---

# 1. Wymagania i funkcje systemu

Baza danych zostanie zrealizowana w **MS SQL Server**

---

## 1. Użytkownicy systemu (Aktorzy)

- **Klient (osoba prywatna lub firma):** składa zamówienia online, wybiera termin dostawy, opłaca zamówienie i sprawdza historię swoich zakupów.
- **Sprzedawca:** obsługuje zamówienia, przyznaje rabaty, wybiera kurierów i zmienia statusy wysyłki.
- **Planista produkcji:** ustala, z jakich części i w jakim czasie powstaje dany mebel, planuje produkcję oraz zatwierdza gotowe wyroby na magazyn.
- **Zarząd:** przegląda raporty sprzedaży, kosztów produkcji i stanów magazynowych.
- **Administrator bazy:** dba o działanie bazy, jej bezpieczeństwo, szybkość oraz uprawnienia użytkowników.

---

## 2. Główne wymagania funkcjonalne

| Funkcja w bazie danych            | Opis działania                                                                                                                                                                                                       |
| :-------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Katalog mebli**                 | Przechowuje produkty podzielone na kategorie (`Products`, `Categories`).                                                                                                                                             |
| **Skład produktów**               | Określa, ile części (metal, tworzywo, śruby) i roboczogodzin potrzeba na 1 sztukę mebla (`NeededParts`, `Parts`).                                                                                                    |
| **Koszt i czas produkcji**        | Liczy koszt wyprodukowania mebla na podstawie cen części i stawki godzinowej. Szacuje czas produkcji w dniach, biorąc pod uwagę dzienne limity części i roboczogodzin (`PartsDaily`).                                |
| **Baza klientów**                 | Zapisuje klientów indywidualnych oraz firmy (`Customers`), wymagając podania 10-cyfrowego NIP-u tylko od firm.                                                                                                       |
| **Zamówienia z magazynu**         | Rejestruje zamówienie (`Orders`, `OrderDetails`) z rabatem i przewoźnikiem, a następnie zmniejsza stan na magazynie (`UnitsInStock`).                                                                                |
| **Zamówienia na brakujący towar** | Jeśli brakuje mebli na magazynie, system sprawdza, czy zdąży je wyprodukować przed datą wymaganą przez klienta (`RequiredDate`). Jeśli tak – automatycznie dodaje zlecenie do planu produkcji (`PlannedProduction`). |
| **Produkcja na magazyn**          | Planista może zlecić produkcję mebli na zapas, bez powiązania z konkretnym zamówieniem (`OrderID IS NULL`).                                                                                                          |
| **Zakończenie produkcji**         | Gdy produkcja się kończy, system automatycznie dodaje gotowe meble do stanu magazynowego i zapisuje historyczny koszt tej partii (`ProductionCost`).                                                                 |
| **Płatności**                     | Rejestruje wpłaty za zamówienia wraz z datą i metodą płatności (`Payments`).                                                                                                                                         |
| **Raporty dla zarządu**           | Umożliwa wgląd do podsumowania kosztów produkcji (tydzień, miesiąc, kwartał, rok), sprzedaży grup produktów, stanów magazynowych i historii zamówień klientów.                                                       |

---

## 3. Wymagania techniczne

- **Poprawność danych:** Baza sama pilnuje zasad (klucze, unikalne maile i NIP-y, brak ujemnych stanów magazynowych, logiczna kolejność dat).
- **Ochrona historii:** Zmiana cen w cenniku nie zmienia kwot na starych zamówieniach ani kosztów już wyprodukowanych partii.
- **Bezpieczeństwo:** Role użytkowników ograniczają dostęp tylko do potrzebnych danych.

---

## 4. Historyjki użytkownika (User Stories)

- **US-01:** Jako **klient** chcę zamówić meble i podać termin dostawy, nawet jeśli nie ma ich teraz na magazynie (o ile firma zdąży je wyprodukować na czas).
- **US-02:** Jako **sprzedawca** chcę przyznać klientowi rabat na zamówienie, aby zachęcić go do zakupu.
- **US-03:** Jako **planista** chcę znać zapotrzebowanie na części i czas pracy dla każdego mebla, aby łatwo wyliczyć koszt i termin realizacji partii.
- **US-04:** Jako **planista** chcę oznaczyć produkcję jako zakończoną, aby gotowe meble automatycznie pojawiły się na stanie magazynowym.
- **US-05:** Jako **członek zarządu** chcę widzieć raporty sprzedaży, kosztów produkcji i stanów magazynowych w różnych okresach, aby oceniać wyniki firmy.

---

## 5. Główne przypadki użycia (Use Cases)

### UC-01: Złożenie zamówienia (z rezerwacją magazynu i planowaniem produkcji)

1. Klient lub sprzedawca wybiera produkty, ich liczbę, kuriera, ewentualny rabat (`Discount`) i oczekiwaną datę dostawy (`RequiredDate`).
2. System sprawdza stan magazynowy (`UnitsInStock`). Dostępne sztuki rezerwuje od razu (pomniejsza `UnitsInStock` i powiększa `UnitsOnOrder`).
3. Dla brakujących sztuk system liczy czas produkcji na podstawie potrzebnych części i dostępnych roboczogodzin dziennie (`NeededParts`, `PartsDaily`).
4. System sprawdza, czy w tabeli `PlannedProduction` znajduje się zaplanowana produkcja na dany `ProductID`, która nie ma przypisanego żadnego zamówienia (`OrderID IS NULL`). Zależnie od brakującej liczby sztuk:
   - **liczba brakujących sztuk równa `Quantity`:** system przypisuje zamówienie (`OrderID`) do istniejącej partii i przesuwa ją przed produkcje niezwiązane z zamówieniami;
   - **liczba brakujących sztuk mniejsza od `Quantity`:** system dzieli zaplanowaną produkcję na dwie oddzielne – jedną przypisaną do zamówienia (przesuniętą przed produkcje na magazyn), a drugą pozostawia ze zmniejszonym `Quantity` i `OrderID IS NULL`;
   - **liczba brakujących sztuk większa od `Quantity` (lub brak wolnej partii):** system planuje nową produkcję z przypisanym `OrderID` i umieszcza ją przed produkcjami niezwiązanymi z zamówieniami.
5. System sprawdza, czy termin zakończenia ostatniej wymaganej partii jest wcześniejszy niż `RequiredDate`:
   - **Jeśli termin jest realny:** system zapisuje zamówienie ze statusem `Do opłacenia` oraz dodaje/aktualizuje wpisy w `PlannedProduction` ze statusem `Zaplanowane`.
   - **Jeśli firma nie zdąży:** system odrzuca zamówienie i informuje o najwcześniejszym możliwym terminie realizacji.

### UC-02: Opłacenie zamówienia

1. Klient dokonuje płatności za złożone zamówienie.
2. System rejestruje wpłatę w tabeli `Payments` (zapisując `Amount`, `PaymentMethod` oraz `PaymentDate`).
3. System sprawdza, czy wpłacona kwota pokrywa wartość zamówienia po uwzględnieniu rabatu (`Discount`). Po potwierdzeniu wpłaty zmienia `OrderStatus` na `Opłacone`.
4. **Ścieżka alternatywna (brak płatności):** jeśli zamówienie nie zostanie opłacone w terminie, zostaje anulowane, zarezerwowane sztuki wracają na `UnitsInStock`, a w powiązanych rekordach `PlannedProduction` pole `OrderID` zmienia się na `NULL` (partia przechodzi na produkcję magazynową).

### UC-03: Rozpoczęcie produkcji partii mebli

1. Planista wybiera zlecenie ze statusem `Zaplanowane` w tabeli `PlannedProduction` i zmienia jego status na `W realizacji`.
2. System sprawdza, czy produkcja jest powiązana z zamówieniem (`OrderID IS NOT NULL`):
   - jeśli `OrderID IS NULL` (produkcja na magazyn) – zlecenie startuje bez dodatkowych warunków;
   - jeśli `OrderID IS NOT NULL` – system weryfikuje, czy zamówienie ma status `Opłacone` lub czy klient jest firmą (`CustomerType = 'Firma'`).
3. Jeśli warunek jest spełniony, status produkcji zmienia się na `W realizacji` (a status powiązanego zamówienia na `W produkcji`). W przeciwnym razie system blokuje rozpoczęcie produkcji i wyświetla komunikat o braku płatności.

### UC-04: Zakończenie produkcji partii mebli

1. Planista zmienia status zlecenia w `PlannedProduction` na `Zakończone`.
2. System utrwala historyczny koszt partii (`ProductionCost`) oraz aktualizuje stany magazynowe produktu w zależności od przeznaczenia zlecenia:
   - **Jeśli `OrderID IS NULL` (produkcja na zapas):** system powiększa wolny stan magazynowy (`UnitsInStock`) o wyprodukowaną liczbę sztuk (`Quantity`).
   - **Jeśli `OrderID IS NOT NULL` (produkcja pod zamówienie):** system nie zmienia `UnitsInStock`, lecz powiększa liczbę sztuk zarezerwowanych pod aktywne zamówienia (`UnitsOnOrder`) o wartość `Quantity`.
3. Dla zleceń powiązanych z zamówieniem (`OrderID IS NOT NULL`) system dodatkowo sprawdza, czy wszystkie zaplanowane partie dla tego zamówienia są ukończone – jeśli tak, zmienia status zamówienia na `Gotowe do wysyłki`.

### UC-05: Przeglądanie raportów przez zarząd

1. Użytkownik z rolą zarządu otwiera wybrany widok raportowy.
2. System wyświetla podsumowanie przychodów (z uwzględnieniem rabatów), kosztów produkcji oraz stanów magazynowych w ujęciu tygodniowym, miesięcznym, kwartalnym lub rocznym.

# 2. Baza danych

## Schemat bazy danych

![Schemat bazy danych](bazy_projekt-2026-12-01_18-15.png)

## Opis poszczególnych tabel

### 1. Categories

Tabela przechowująca kategorie mebli oraz wyposażenia (np. biurka gamingowe, fotele biurowe, stojaki na projektory).

- **Kod DDL:**

```sql
CREATE TABLE Categories (
    CategoryID int NOT NULL,
    CategoryName nvarchar(30) NOT NULL,
    CategoryDescription nvarchar(255) NOT NULL,
    CONSTRAINT Categories_pk PRIMARY KEY (CategoryID)
);
```

- **Opis atrybutów:**

| Nazwa atrybutu        | Typ danych      | Warunki integralności     | Opis / Znaczenie                   |
| :-------------------- | :-------------- | :------------------------ | :--------------------------------- |
| `CategoryID`          | `int`           | `PRIMARY KEY`, `NOT NULL` | Unikalny identyfikator kategorii   |
| `CategoryName`        | `nvarchar(30)`  | `NOT NULL`                | Nazwa kategorii                    |
| `CategoryDescription` | `nvarchar(255)` | `NOT NULL`                | Opis przeznaczenia danej kategorii |

---

### 2. Products

Główna tabela produktów oferowanych przez firmę. Przechowuje informacje o cenie, opisie oraz stanie w magazynie.

- **Kod DDL:**

```sql
CREATE TABLE Products (
    ProductID int NOT NULL,
    ProductName nvarchar(30) NOT NULL,
    UnitPrice decimal(19,2) NOT NULL,
    ProductDescription nvarchar(255) NOT NULL,
    CategoryID int NOT NULL,
    UnitsInStock int NOT NULL,
    UnitsOnOrder int NOT NULL,
    CONSTRAINT ProductID PRIMARY KEY (ProductID),
    CONSTRAINT Products_Categories FOREIGN KEY (CategoryID) REFERENCES Categories (CategoryID)
);
```

- **Opis atrybutów:**

| Nazwa atrybutu       | Typ danych      | Warunki integralności     | Opis / Znaczenie                                             |
| :------------------- | :-------------- | :------------------------ | :----------------------------------------------------------- |
| `ProductID`          | `int`           | `PRIMARY KEY`, `NOT NULL` | Unikalny identyfikator gotowego produktu                     |
| `ProductName`        | `nvarchar(30)`  | `NOT NULL`                | Nazwa mebla/wyposażenia                                      |
| `UnitPrice`          | `decimal(19,2)` | `NOT NULL`                | Cena jednostkowa produktu                                    |
| `ProductDescription` | `nvarchar(255)` | `NOT NULL`                | Opis techniczny                                              |
| `CategoryID`         | `int`           | `FOREIGN KEY`, `NOT NULL` | Odniesienie do kategorii z tabeli `Categories`               |
| `UnitsInStock`       | `int`           | `NOT NULL`                | Bieżąca liczba sztuk dostępna w magazynie                    |
| `UnitsOnOrder`       | `int`           | `NOT NULL`                | Liczba sztuk produktu zarezerwowana w aktywnych zamówieniach |

---

### 3. Parts

Ewidencja części składowych, surowców i robocizny wykorzystywanych w procesie wytwarzania mebli wraz z dzienną zdolnością ich pozyskania/wytworzenia.

- **Kod DDL:**

```sql
CREATE TABLE Parts (
    PartID int NOT NULL,
    PartName nvarchar(30) NOT NULL,
    PartType nvarchar(15) NOT NULL,
    UnitPrice decimal(19,2) NOT NULL,
    PartsDaily int NOT NULL,
    CONSTRAINT Parts_pk PRIMARY KEY (PartID)
);
```

- **Opis atrybutów:**

| Nazwa atrybutu | Typ danych      | Warunki integralności     | Opis / Znaczenie                                                   |
| :------------- | :-------------- | :------------------------ | :----------------------------------------------------------------- |
| `PartID`       | `int`           | `PRIMARY KEY`, `NOT NULL` | Unikalny identyfikator części                                      |
| `PartName`     | `nvarchar(30)`  | `NOT NULL`                | Nazwa elementu                                                     |
| `PartType`     | `nvarchar(15)`  | `NOT NULL`                | Rodzaj części                                                      |
| `UnitPrice`    | `decimal(19,2)` | `NOT NULL`                | Koszt jednostkowy zakupu części lub stawka za jednostkę robocizny  |
| `PartsDaily`   | `int`           | `NOT NULL`                | Maksymalna dzienna liczba sztuk części możliwa do użycia/produkcji |

---

### 4. NeededParts

Określa ile jednostek danej części potrzeba do wyprodukowania jednej sztuki danego produktu.

- **Kod DDL:**

```sql
CREATE TABLE NeededParts (
    PartID int NOT NULL,
    ProductID int NOT NULL,
    Quantity int NOT NULL,
    CONSTRAINT NeededParts_pk PRIMARY KEY (ProductID, PartID),
    CONSTRAINT NeededParts_Parts FOREIGN KEY (PartID) REFERENCES Parts (PartID),
    CONSTRAINT Products_NeededParts FOREIGN KEY (ProductID) REFERENCES Products (ProductID)
);
```

- **Opis atrybutów:**

| Nazwa atrybutu | Typ danych | Warunki integralności                    | Opis / Znaczenie                                         |
| :------------- | :--------- | :--------------------------------------- | :------------------------------------------------------- |
| `ProductID`    | `int`      | `PRIMARY KEY`, `FOREIGN KEY`, `NOT NULL` | Identyfikator produktu gotowego `Products`               |
| `PartID`       | `int`      | `PRIMARY KEY`, `FOREIGN KEY`, `NOT NULL` | Identyfikator części składowej tabela `Parts`            |
| `Quantity`     | `int`      | `NOT NULL`                               | Liczba sztuk części wymagana do złożenia 1 szt. produktu |

---

### 5. Customers

Rejestr klientów sklepu – zarówno klientów indywidualnych, jak i firm.

- **Kod DDL:**

```sql
CREATE TABLE Customers (
    CustomerID int NOT NULL,
    CustomerType nvarchar(15) NOT NULL,
    CustomerName nvarchar(30) NOT NULL,
    NIP varchar(10) NULL,
    Address nvarchar(50) NOT NULL,
    PhoneNumber varchar(20) NOT NULL,
    Email nvarchar(50) NOT NULL,
    CONSTRAINT Customers_pk PRIMARY KEY (CustomerID)
);
```

- **Opis atrybutów:**

| Nazwa atrybutu | Typ danych     | Warunki integralności     | Opis / Znaczenie                                              |
| :------------- | :------------- | :------------------------ | :------------------------------------------------------------ |
| `CustomerID`   | `int`          | `PRIMARY KEY`, `NOT NULL` | Unikalny identyfikator klienta w systemie                     |
| `CustomerType` | `nvarchar(15)` | `NOT NULL`                | Typ klienta ("indywidualny", "firma")                         |
| `CustomerName` | `nvarchar(30)` | `NOT NULL`                | Imię i nazwisko klienta lub pełna nazwa firmy                 |
| `NIP`          | `varchar(10)`  | `NULL`                    | Numer NIP (wymagany dla firm, opcjonalny dla osób prywatnych) |
| `Address`      | `nvarchar(50)` | `NOT NULL`                | Adres do wysyłki                                              |
| `PhoneNumber`  | `varchar(20)`  | `NOT NULL`                | Numer telefonu kontaktowego                                   |
| `Email`        | `nvarchar(50)` | `NOT NULL`                | Adres e-mail do powiadomień i faktur                          |

---

### 6. Shippers

Lista przewoźników realizujących dostawy zamówionych mebli.

- **Kod DDL:**

```sql
CREATE TABLE Shippers (
    ShipperID int NOT NULL,
    CompanyName nvarchar(30) NOT NULL,
    CONSTRAINT Shippers_pk PRIMARY KEY (ShipperID)
);
```

- **Opis atrybutów:**

| Nazwa atrybutu | Typ danych     | Warunki integralności     | Opis / Znaczenie                   |
| :------------- | :------------- | :------------------------ | :--------------------------------- |
| `ShipperID`    | `int`          | `PRIMARY KEY`, `NOT NULL` | Unikalny identyfikator przewoźnika |
| `CompanyName`  | `nvarchar(30)` | `NOT NULL`                | Nazwa przewoźnika                  |

---

### 7. Orders

Tabela zamówień złożonych przez klientów. Przechowuje kluczowe daty, status realizacji oraz przyznany rabat.

- **Kod DDL:**

```sql
CREATE TABLE Orders (
    OrderID int NOT NULL,
    CustomerID int NOT NULL,
    ShipperID int NOT NULL,
    Discount decimal(3,2) NOT NULL,
    OrderDate date NOT NULL,
    RequiredDate date NOT NULL,
    ShippedDate date NULL,
    OrderStatus nvarchar(12) NOT NULL,
    CONSTRAINT Orders_pk PRIMARY KEY (OrderID),
    CONSTRAINT Orders_Customers FOREIGN KEY (CustomerID) REFERENCES Customers (CustomerID),
    CONSTRAINT Shippers_Orders FOREIGN KEY (ShipperID) REFERENCES Shippers (ShipperID)
);
```

- **Opis atrybutów:**

| Nazwa atrybutu | Typ danych     | Warunki integralności     | Opis / Znaczenie                                                         |
| :------------- | :------------- | :------------------------ | :----------------------------------------------------------------------- |
| `OrderID`      | `int`          | `PRIMARY KEY`, `NOT NULL` | Unikalny identyfikator zamówienia                                        |
| `CustomerID`   | `int`          | `FOREIGN KEY`, `NOT NULL` | Identyfikator klienta zamawiającego `Customers`                          |
| `ShipperID`    | `int`          | `FOREIGN KEY`, `NOT NULL` | Identyfikator wybranego przewoźnika `Shippers`                           |
| `Discount`     | `decimal(3,2)` | `NOT NULL`                | Wartość rabatu w przedziale [0, 1)                                       |
| `OrderDate`    | `date`         | `NOT NULL`                | Data złożenia zamówienia                                                 |
| `RequiredDate` | `date`         | `NOT NULL`                | Termin realizacji oczekiwany przez klienta                               |
| `ShippedDate`  | `date`         | `NULL`                    | Rzeczywista data wysyłki zamówienia do klienta                           |
| `OrderStatus`  | `nvarchar(12)` | `NOT NULL`                | Status zamówienia (np. "Nowe", "W produkcji", "Wysłane", "Zrealizowane") |

---

### 8. OrderDetails

Tabela pozycji zamówień łącząca zamówienia z kupowanymi produktami.

- **Kod DDL:**

```sql
CREATE TABLE OrderDetails (
    OrderID int NOT NULL,
    ProductID int NOT NULL,
    Quantity int NOT NULL,
    UnitPrice decimal(19,2) NOT NULL,
    CONSTRAINT OrderDetails_pk PRIMARY KEY (OrderID, ProductID),
    CONSTRAINT Orders_OrderDetails FOREIGN KEY (OrderID) REFERENCES Orders (OrderID),
    CONSTRAINT Products_OrderDetails FOREIGN KEY (ProductID) REFERENCES Products (ProductID)
);
```

- **Opis atrybutów:**

| Nazwa atrybutu | Typ danych      | Warunki integralności                    | Opis / Znaczenie                                         |
| :------------- | :-------------- | :--------------------------------------- | :------------------------------------------------------- |
| `OrderID`      | `int`           | `PRIMARY KEY`, `FOREIGN KEY`, `NOT NULL` | Identyfikator zamówienia `Orders`                        |
| `ProductID`    | `int`           | `PRIMARY KEY`, `FOREIGN KEY`, `NOT NULL` | Identyfikator produktu `Products`                        |
| `Quantity`     | `int`           | `NOT NULL`                               | Zamówiona liczba sztuk produktu                          |
| `UnitPrice`    | `decimal(19,2)` | `NOT NULL`                               | Cena jednostkowa produktu w chwili składania zamówienia. |

---

### 9. Payments

Ewidencja wpłat i płatności internetowych powiązanych z zamówieniami.

- **Kod DDL:**

```sql
CREATE TABLE Payments (
    PaymentID uniqueidentifier NOT NULL,
    OrderID int NOT NULL,
    Amount decimal(19,2) NOT NULL,
    PaymentMethod nvarchar(15) NULL,
    PaymentDate date NULL,
    CONSTRAINT Payments_pk PRIMARY KEY (PaymentID),
    CONSTRAINT Orders_Payments FOREIGN KEY (OrderID) REFERENCES Orders (OrderID)
);
```

- **Opis atrybutów:**

| Nazwa atrybutu  | Typ danych         | Warunki integralności     | Opis / Znaczenie                             |
| :-------------- | :----------------- | :------------------------ | :------------------------------------------- |
| `PaymentID`     | `uniqueidentifier` | `PRIMARY KEY`, `NOT NULL` | Unikalny identyfikator płatności             |
| `OrderID`       | `int`              | `FOREIGN KEY`, `NOT NULL` | Identyfikator opłacanego zamówienia `Orders` |
| `Amount`        | `decimal(19,2)`    | `NOT NULL`                | Zarejestrowana kwota transakcji              |
| `PaymentMethod` | `nvarchar(15)`     | `NULL`                    | Metoda płatności (np. "Karta", "BLIK")       |
| `PaymentDate`   | `date`             | `NULL`                    | Data zaksięgowania płatności                 |

---

### 10. PlannedProduction

Szczegóły zaplanowanego harmonogramu produkcji asortymentu wraz z kosztem wytworzenia i opcjonalnym powiązaniem z zamówieniem klienta.

- **Kod DDL:**

```sql
CREATE TABLE PlannedProduction (
    ProductionID int NOT NULL,
    ProductID int NOT NULL,
    OrderID int NULL,
    Quantity int NOT NULL,
    ProductionCost decimal(19,2) NOT NULL,
    ProductionStart date NOT NULL,
    ProductionEnd date NOT NULL,
    Status nvarchar(12) NOT NULL,
    CONSTRAINT PlannedProduction_pk PRIMARY KEY (ProductionID),
    CONSTRAINT PlannedProduction_Orders FOREIGN KEY (OrderID) REFERENCES Orders (OrderID),
    CONSTRAINT PlannedProduction_Products FOREIGN KEY (ProductID) REFERENCES Products (ProductID)
);
```

- **Opis atrybutów:**

| Nazwa atrybutu    | Typ danych      | Warunki integralności     | Opis / Znaczenie                                                |
| :---------------- | :-------------- | :------------------------ | :-------------------------------------------------------------- |
| `ProductionID`    | `int`           | `PRIMARY KEY`, `NOT NULL` | Unikalny identyfikator zlecenia                                 |
| `ProductID`       | `int`           | `FOREIGN KEY`, `NOT NULL` | Identyfikator produktu do wyprodukowania `Products`             |
| `OrderID`         | `int`           | `FOREIGN KEY`, `NULL`     | Opcjonalny identyfikator powiązanego zamówienia `Orders`        |
| `Quantity`        | `int`           | `NOT NULL`                | Liczba sztuk zaplanowana do wyprodukowania                      |
| `ProductionCost`  | `decimal(19,2)` | `NOT NULL`                | Całkowity koszt wyprodukowania zaplanowanej partii              |
| `ProductionStart` | `date`          | `NOT NULL`                | Planowana data rozpoczęcia produkcji                            |
| `ProductionEnd`   | `date`          | `NOT NULL`                | Szacowana data ukończenia partii mebli                          |
| `Status`          | `nvarchar(12)`  | `NOT NULL`                | Stan zlecenia (np. "Zaplanowane", "W realizacji", "Zakończone") |

# 3. Widoki, procedury/funkcje, triggery

## Widoki

## Procedury/funkcje

## Triggery
