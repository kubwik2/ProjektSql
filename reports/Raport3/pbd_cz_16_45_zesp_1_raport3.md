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
- **Planista produkcji:** ustala, z jakich części i w jakim czasie powstaje dany mebel, zarządza mocami fabryki (`FactoryCapacity`), planuje produkcję oraz aktualizuje statusy zleceń produkcyjnych (`ProductionAllocation`).
- **Zarząd:** przegląda raporty sprzedaży, kosztów produkcji i stanów magazynowych.
- **Administrator bazy:** dba o działanie bazy, jej bezpieczeństwo, szybkość oraz uprawnienia użytkowników.

---

## 2. Główne wymagania funkcjonalne

| Funkcja w bazie danych            | Opis działania                                                                                                                                                                                                                                                                                                  |
| :-------------------------------- | :-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Katalog mebli**                 | Przechowuje produkty podzielone na kategorie (`Products`, `Categories`) wraz z liczbą wymaganych roboczogodzin (`WorkHoursNeeded`), docelowym stanem magazynowym (`TargetStockLevel`) i oznaczeniem wycofania (`Discontinued`).                                                                                 |
| **Skład produktów**               | Określa, ile części (metal, tworzywo, elementy łączące) potrzeba na 1 sztukę mebla (`NeededParts`, `Parts`).                                                                                                                                                                                                    |
| **Koszt i czas produkcji**        | Liczy koszt wyprodukowania partii (`ProductionCost`) na podstawie cen części i stawki godzinowej (`HourlyLaborRate`), utrwalając go przy planowaniu w `PlannedProduction`. Szacuje czas produkcji w dniach na podstawie `WorkHoursNeeded` i dziennych mocy roboczogodzin (`FactoryCapacity`).                   |
| **Baza klientów**                 | Zapisuje klientów indywidualnych oraz firmy (`Customers`), wymagając podania 10-cyfrowego NIP-u tylko od firm.                                                                                                                                                                                                  |
| **Zamówienia z magazynu**         | Rejestruje zamówienie (`Orders`, `OrderDetails`) z rabatem i przewoźnikiem; wolny stan magazynowy wyliczany jest dynamicznie z wyprodukowanych sztuk (`ProductionAllocation`) pomniejszonych o niepokrytą produkcją część aktywnych zamówień.                                                                   |
| **Zamówienia na brakujący towar** | Jeśli brakuje mebli w magazynie, system sprawdza wolne moce (`FactoryCapacity`, `PlannedProduction`) i czy zdąży je wyprodukować przed datą wymaganą przez klienta (`RequiredDate`). Jeśli tak – po zapisaniu zamówienia automatycznie dodaje produkcję do planu (`PlannedProduction`, `ProductionAllocation`). |
| **Produkcja na magazyn**          | Planista może zlecić produkcję mebli na zapas, bez powiązania z konkretnym zamówieniem (`OrderID IS NULL`), lub uruchomić funkcję bazy automatycznie planującą uzupełnienie zapasów do `TargetStockLevel` oraz produkcję zastępczą po awariach.                                                                 |
| **Zakończenie produkcji**         | Gdy zlecenie produkcji otrzymuje status `Wyprodukowane` w `ProductionAllocation`, gotowe meble zasilają wolny magazyn lub realizują zamówienie (koszt `ProductionCost` utrwalany jest już przy planowaniu partii). Obsługiwane są też awarie (`Awaria`).                                                        |
| **Płatności**                     | Rejestruje wpłaty za zamówienia wraz z datą i metodą płatności (`Payments`).                                                                                                                                                                                                                                    |
| **Raporty dla zarządu**           | Umożliwa wgląd do podsumowania kosztów produkcji (tydzień, miesiąc, kwartał, rok), sprzedaży grup produktów, stanów magazynowych i historii zamówień klientów.                                                                                                                                                  |

---

## 3. Wymagania techniczne

- **Poprawność danych:** Baza sama pilnuje zasad (klucze, unikalne nazwy i maile, walidacja 10-cyfrowego NIP-u, dodatnie ceny i ilości, spójność `ProductID` między partią a zamówieniem, logiczna kolejność dat oraz dozwolone statusy).
- **Ochrona historii:** Zmiana cen w cenniku lub stawki robocizny (`HourlyLaborRate`) nie zmienia kwot na starych zamówieniach (`OrderDetails.UnitPrice`) ani kosztów już zaplanowanych lub wyprodukowanych partii (`PlannedProduction.ProductionCost`).
- **Bezpieczeństwo:** Role użytkowników ograniczają dostęp tylko do potrzebnych danych.

---

## 4. Historyjki użytkownika (User Stories)

- **US-01:** Jako **klient** chcę zamówić meble i podać termin dostawy, nawet jeśli nie ma ich teraz na magazynie (o ile firma zdąży je wyprodukować na czas).
- **US-02:** Jako **sprzedawca** chcę przyznać klientowi rabat na zamówienie, aby zachęcić go do zakupu.
- **US-03:** Jako **planista** chcę znać zapotrzebowanie na części i czas pracy dla każdego mebla, aby łatwo wyliczyć koszt i termin realizacji partii.
- **US-04:** Jako **planista** chcę oznaczyć produkcję jako zakończoną, aby gotowe meble automatycznie pojawiły się na stanie magazynowym.
- **US-05:** Jako **członek zarządu** chcę widzieć raporty sprzedaży, kosztów produkcji i stanów magazynowych w różnych okresach, aby oceniać wyniki firmy.
- **US-06:** Jako **planista** chcę, aby baza automatycznie zaplanowała produkcję uzupełniającą braki względem `TargetStockLevel` oraz produkcję zastępczą po awariach z uwzględnieniem dziennych mocy fabryki.

---

## 5. Główne przypadki użycia (Use Cases)

### UC-01: Złożenie zamówienia (z rezerwacją magazynu i planowaniem produkcji)

1. Klient lub sprzedawca wybiera aktywne produkty (`Discontinued = 0`), ich liczbę, kuriera, ewentualny rabat (`Discount`) i oczekiwaną datę dostawy (`RequiredDate`).
2. System sprawdza wolny stan magazynowy produktu (wyprodukowane zlecenia na magazyn `OrderID IS NULL`, `Status = 'Wyprodukowane'` pomniejszone o część nieanulowanych zamówień z `OrderDetails`, która nie ma przypisanej produkcji o statusie `Zaplanowane`, `W realizacji` lub `Wyprodukowane`). Dostępne sztuki pokrywają część lub całość zamówienia od razu.
3. Dla brakujących sztuk system liczy czas produkcji na podstawie potrzebnych roboczogodzin (`WorkHoursNeeded`) oraz dostępnych dziennych mocy przerobowych fabryki (`DailyWorkHours`, `PlannedProduction`).
4. System weryfikuje i symuluje harmonogram przed `RequiredDate` (bez wcześniejszego zapisu zleceń z niepustym `OrderID`), sprawdzając, czy w `ProductionAllocation` znajduje się zaplanowana produkcja na magazyn (`OrderID IS NULL`, `Status = 'Zaplanowane'`) do przejęcia lub podziału, bądź czy dostępne moce pozwalają zaplanować nowe lub powiększyć istniejące dzienne partie w `PlannedProduction` dla `(ProductID, ProductionDate)` z właściwym `CapacityID` (w razie potrzeby rozkładając produkcję na wiele dni).
5. System sprawdza, czy termin zakończenia ostatniej wymaganej partii mieści się przed `RequiredDate`:
   - **Jeśli termin jest realny:** w jednej transakcji system **najpierw** zapisuje zamówienie w `Orders` (ze statusem `Nowe` lub `Do opłacenia`) i pozycje w `OrderDetails`, a **następnie** tworzy lub aktualizuje partie w `PlannedProduction` (z wyliczonym `ProductionCost`) oraz dodaje/przypisuje powiązane zlecenia w `ProductionAllocation` ze statusem `Zaplanowane`.
   - **Jeśli firma nie zdąży:** system odrzuca zamówienie i informuje o najwcześniejszym możliwym terminie realizacji.

### UC-02: Opłacenie zamówienia

1. Klient dokonuje płatności za złożone zamówienie.
2. System rejestruje wpłatę w tabeli `Payments` (zapisując `Amount`, `PaymentMethod` oraz `PaymentDate`).
3. System sprawdza, czy wpłacona kwota pokrywa wartość zamówienia po uwzględnieniu rabatu (`Discount`). Po potwierdzeniu wpłaty zmienia `OrderStatus` na `Opłacone` – a jeśli całe zamówienie zostało w 100% pokryte z wolnego stanu magazynowego i nie wymaga żadnej produkcji, zamówienie przechodzi bezpośrednio na status `Gotowe do wysyłki` (dla klienta `Firma` przejście to może nastąpić od razu po przyjęciu zamówienia z magazynu).
4. **Ścieżka alternatywna (anulowanie / brak płatności):** jeśli zamówienie nie zostanie opłacone w terminie lub zostanie anulowane (`OrderStatus = 'Anulowane'`), powiązane niezrealizowane zlecenia w `ProductionAllocation` (`Zaplanowane`, `W realizacji`) przechodzą na produkcję magazynową (`OrderID = NULL`) albo otrzymują status `Anulowane` (co pomniejsza `Quantity` i `ProductionCost` w `PlannedProduction` lub usuwa pustą partię, zwalniając roboczogodziny), natomiast sztuki już `Wyprodukowane` wracają do wolnej puli magazynowej (`OrderID = NULL`).

### UC-03: Rozpoczęcie produkcji partii mebli

1. Planista wybiera zlecenie ze statusem `Zaplanowane` w tabeli `ProductionAllocation` (powiązane z dzienną partią w `PlannedProduction`) i zmienia jego status na `W realizacji`.
2. System sprawdza, czy produkcja jest powiązana z zamówieniem (`OrderID IS NOT NULL`):
   - jeśli `OrderID IS NULL` (produkcja na magazyn) – zlecenie startuje bez dodatkowych warunków;
   - jeśli `OrderID IS NOT NULL` – system weryfikuje, czy zamówienie jest nieanulowane (`OrderStatus IN (N'Nowe', N'Do opłacenia', N'Opłacone', N'W produkcji')`) oraz czy ma status `Opłacone` (lub `W produkcji`) albo czy klient jest firmą (`CustomerType = 'Firma'`).
3. Jeśli warunek jest spełniony, status zlecenia zmienia się na `W realizacji` (a status powiązanego zamówienia na `W produkcji`). W przeciwnym razie system blokuje rozpoczęcie produkcji i wyświetla komunikat o braku płatności lub anulowaniu zamówienia.

### UC-04: Zakończenie produkcji partii mebli (oraz obsługa awarii)

1. Planista zmienia status zlecenia w `ProductionAllocation` na `Wyprodukowane` (lub w przypadku usterki – na `Awaria`).
2. Historyczny koszt partii (`PlannedProduction.ProductionCost`, wyliczony z cen części `NeededParts` × `Parts.UnitPrice` i robocizny `WorkHoursNeeded` × `HourlyLaborRate`) został już utrwalony na etapie planowania partii. Dla zlecenia o statusie `Wyprodukowane`:
   - **Jeśli `OrderID IS NULL` (produkcja na zapas):** wyprodukowane sztuki automatycznie powiększają wolny stan magazynowy produktu.
   - **Jeśli `OrderID IS NOT NULL` (produkcja pod zamówienie):** wyprodukowane sztuki realizują zapotrzebowanie przypisanego zamówienia.
3. Dla zleceń powiązanych z zamówieniem (`OrderID IS NOT NULL`) system dodatkowo sprawdza, czy dla wszystkich pozycji zamówienia suma sztuk o statusie `Wyprodukowane` (wraz z częścią pokrytą z magazynu) w pełni pokrywa zamówioną ilość (`OrderDetails.Quantity`) – uwzględniając konieczność zastąpienia ewentualnej `Awarii` nową wyprodukowaną partią; jeśli tak, zmienia status zamówienia na `Gotowe do wysyłki`.
4. **Ścieżka alternatywna (`Awaria`):** sztuki oznaczone jako `Awaria` nie powiększają stanu magazynowego ani nie realizują zamówienia; w ich miejsce należy zaplanować produkcję zastępczą w kolejnym wolnym terminie.

### UC-05: Przeglądanie raportów przez zarząd

1. Użytkownik z rolą zarządu otwiera wybrany widok raportowy.
2. System wyświetla podsumowanie przychodów (z uwzględnieniem rabatów), kosztów produkcji (z `PlannedProduction` i `FactoryCapacity`, z pominięciem ewentualnych zleceń `Anulowane`) oraz stanów magazynowych względem `TargetStockLevel` w ujęciu tygodniowym, miesięcznym, kwartalnym lub rocznym.

### UC-06: Automatyczne planowanie produkcji (uzupełnianie magazynu i zastępowanie awarii)

1. Planista uruchamia funkcję bazy do automatycznego planowania produkcji (dla wybranego produktu lub wszystkich aktywnych produktów z `Discontinued = 0`), podając horyzont czasowy.
2. System wylicza braki względem docelowego poziomu zapasów (`TargetStockLevel`), uwzględniając wyłącznie sztuki niepowiązane z zamówieniami (wolny stan magazynowy oraz już zaplanowaną lub trwającą produkcję na magazyn z `OrderID IS NULL`). Niezależnie wykrywa też nieuzupełnione braki wynikające ze zleceń o statusie `Awaria`.
3. Dla brakujących sztuk system wyznacza wymagane roboczogodziny (`WorkHoursNeeded`) i analizuje wolne dzienne moce fabryki (`DailyWorkHours` pomniejszone o obciążenie w `PlannedProduction`).
4. W ramach dostępnych mocy system automatycznie tworzy lub powiększa dzienne partie w `PlannedProduction` (przypisując właściwe `CapacityID` i aktualizując `ProductionCost`) oraz dodaje zlecenia ze statusem `Zaplanowane` w `ProductionAllocation` (`OrderID IS NULL` dla zapasów magazynowych lub powiązane z `(OrderID, ProductID)` przy zastępowaniu awarii pod aktywne zamówienie).

# 2. Baza danych

## Schemat bazy danych

![Schemat bazy danych](database_diagram.png)

## Opis poszczególnych tabel

### 1. Categories

Tabela przechowująca kategorie mebli oraz wyposażenia (np. biurka gamingowe, fotele biurowe, stojaki na projektory).

- **Kod DDL:**

```sql
CREATE TABLE Categories (
    CategoryID int  NOT NULL,
    CategoryName nvarchar(30)  NOT NULL,
    CategoryDescription nvarchar(255)  NOT NULL,
    CONSTRAINT Categories_pk PRIMARY KEY  (CategoryID),
    CONSTRAINT Categories_CategoryName_uq UNIQUE (CategoryName)
);
```

- **Opis atrybutów:**

| Nazwa atrybutu        | Typ danych      | Warunki integralności     | Opis / Znaczenie                   |
| :-------------------- | :-------------- | :------------------------ | :--------------------------------- |
| `CategoryID`          | `int`           | `PRIMARY KEY`, `NOT NULL` | Unikalny identyfikator kategorii   |
| `CategoryName`        | `nvarchar(30)`  | `UNIQUE`, `NOT NULL`      | Nazwa kategorii                    |
| `CategoryDescription` | `nvarchar(255)` | `NOT NULL`                | Opis przeznaczenia danej kategorii |

---

### 2. Products

Główna tabela produktów oferowanych przez firmę. Przechowuje informacje o cenie, opisie, liczbie wymaganych roboczogodzin, docelowym poziomie zapasów oraz o tym, czy produkt został wycofany ze sprzedaży.

- **Kod DDL:**

```sql
CREATE TABLE Products (
    ProductID int  NOT NULL,
    ProductName nvarchar(30)  NOT NULL,
    UnitPrice decimal(19,2)  NOT NULL,
    ProductDescription nvarchar(255)  NOT NULL,
    CategoryID int  NOT NULL,
    WorkHoursNeeded decimal(6,2)  NOT NULL,
    TargetStockLevel int  NOT NULL,
    Discontinued bit  NOT NULL,
    CONSTRAINT Products_pk PRIMARY KEY  (ProductID),
    CONSTRAINT Products_ProductName_uq UNIQUE (ProductName),
    CONSTRAINT Products_UnitPrice_ck CHECK (UnitPrice > 0),
    CONSTRAINT Products_WorkHours_ck CHECK (WorkHoursNeeded > 0),
    CONSTRAINT Products_TargetStock_ck CHECK (TargetStockLevel >= 0)
);

ALTER TABLE Products ADD CONSTRAINT Products_Categories
    FOREIGN KEY (CategoryID)
    REFERENCES Categories (CategoryID);
```

- **Opis atrybutów:**

| Nazwa atrybutu       | Typ danych      | Warunki integralności                       | Opis / Znaczenie                                                    |
| :------------------- | :-------------- | :------------------------------------------ | :------------------------------------------------------------------ |
| `ProductID`          | `int`           | `PRIMARY KEY`, `NOT NULL`                   | Unikalny identyfikator gotowego produktu                            |
| `ProductName`        | `nvarchar(30)`  | `UNIQUE`, `NOT NULL`                        | Nazwa mebla/wyposażenia                                             |
| `UnitPrice`          | `decimal(19,2)` | `NOT NULL`, `CHECK (UnitPrice > 0)`         | Cena jednostkowa produktu                                           |
| `ProductDescription` | `nvarchar(255)` | `NOT NULL`                                  | Opis techniczny                                                     |
| `CategoryID`         | `int`           | `FOREIGN KEY`, `NOT NULL`                   | Odniesienie do kategorii z tabeli `Categories`                      |
| `WorkHoursNeeded`    | `decimal(6,2)`  | `NOT NULL`, `CHECK (WorkHoursNeeded > 0)`   | Liczba roboczogodzin potrzebna do wyprodukowania 1 szt. produktu    |
| `TargetStockLevel`   | `int`           | `NOT NULL`, `CHECK (TargetStockLevel >= 0)` | Docelowy stan magazynowy produktu                                   |
| `Discontinued`       | `bit`           | `NOT NULL`                                  | Informacja o wycofaniu ze sprzedaży (`0` – aktywny, `1` – wycofany) |

---

### 3. Parts

Ewidencja części składowych i surowców wykorzystywanych w procesie wytwarzania mebli.

- **Kod DDL:**

```sql
CREATE TABLE Parts (
    PartID int  NOT NULL,
    PartName nvarchar(30)  NOT NULL,
    PartType nvarchar(20)  NOT NULL,
    UnitPrice decimal(19,2)  NOT NULL,
    CONSTRAINT Parts_pk PRIMARY KEY  (PartID),
    CONSTRAINT Parts_PartName_uq UNIQUE (PartName),
    CONSTRAINT Parts_PartType_ck CHECK (PartType IN (N'Metal', N'Tworzywo', N'Element łączący')),
    CONSTRAINT Parts_UnitPrice_ck CHECK (UnitPrice > 0)
);
```

- **Opis atrybutów:**

| Nazwa atrybutu | Typ danych      | Warunki integralności                                                         | Opis / Znaczenie                |
| :------------- | :-------------- | :---------------------------------------------------------------------------- | :------------------------------ |
| `PartID`       | `int`           | `PRIMARY KEY`, `NOT NULL`                                                     | Unikalny identyfikator części   |
| `PartName`     | `nvarchar(30)`  | `UNIQUE`, `NOT NULL`                                                          | Nazwa elementu                  |
| `PartType`     | `nvarchar(20)`  | `NOT NULL`, `CHECK (PartType IN (N'Metal', N'Tworzywo', N'Element łączący'))` | Rodzaj części                   |
| `UnitPrice`    | `decimal(19,2)` | `NOT NULL`, `CHECK (UnitPrice > 0)`                                           | Koszt jednostkowy zakupu części |

---

### 4. NeededParts

Określa ile jednostek danej części potrzeba do wyprodukowania jednej sztuki danego produktu.

- **Kod DDL:**

```sql
CREATE TABLE NeededParts (
    PartID int  NOT NULL,
    ProductID int  NOT NULL,
    Quantity int  NOT NULL,
    CONSTRAINT NeededParts_pk PRIMARY KEY  (ProductID,PartID),
    CONSTRAINT NeededParts_Quantity_ck CHECK (Quantity > 0)
);

ALTER TABLE NeededParts ADD CONSTRAINT NeededParts_Parts
    FOREIGN KEY (PartID)
    REFERENCES Parts (PartID);

ALTER TABLE NeededParts ADD CONSTRAINT Products_NeededParts
    FOREIGN KEY (ProductID)
    REFERENCES Products (ProductID);
```

- **Opis atrybutów:**

| Nazwa atrybutu | Typ danych | Warunki integralności                    | Opis / Znaczenie                                         |
| :------------- | :--------- | :--------------------------------------- | :------------------------------------------------------- |
| `ProductID`    | `int`      | `PRIMARY KEY`, `FOREIGN KEY`, `NOT NULL` | Identyfikator produktu gotowego `Products`               |
| `PartID`       | `int`      | `PRIMARY KEY`, `FOREIGN KEY`, `NOT NULL` | Identyfikator części składowej tabela `Parts`            |
| `Quantity`     | `int`      | `NOT NULL`, `CHECK (Quantity > 0)`       | Liczba sztuk części wymagana do złożenia 1 szt. produktu |

---

### 5. FactoryCapacity

Tabela przechowująca historyczne i bieżące parametry mocy przerobowych fabryki (dzienna liczba roboczogodzin oraz stawka za godzinę robocizny) wraz z przedziałami ich obowiązywania.

- **Kod DDL:**

```sql
CREATE TABLE FactoryCapacity (
    CapacityID int  NOT NULL,
    EffectiveFrom date  NOT NULL,
    EffectiveTo date  NULL,
    DailyWorkHours decimal(6,2)  NOT NULL,
    HourlyLaborRate decimal(19,2)  NOT NULL,
    CONSTRAINT FactoryCapacity_pk PRIMARY KEY  (CapacityID),
    CONSTRAINT FactoryCapacity_EffectiveFrom_uq UNIQUE (EffectiveFrom),
    CONSTRAINT FactoryCapacity_Dates_ck CHECK (EffectiveTo IS NULL OR EffectiveTo >= EffectiveFrom),
    CONSTRAINT FactoryCapacity_DailyHours_ck CHECK (DailyWorkHours > 0),
    CONSTRAINT FactoryCapacity_HourlyRate_ck CHECK (HourlyLaborRate > 0)
);
```

- **Opis atrybutów:**

| Nazwa atrybutu    | Typ danych      | Warunki integralności                                                 | Opis / Znaczenie                                                       |
| :---------------- | :-------------- | :-------------------------------------------------------------------- | :--------------------------------------------------------------------- |
| `CapacityID`      | `int`           | `PRIMARY KEY`, `NOT NULL`                                             | Unikalny identyfikator konfiguracji mocy przerobowych                  |
| `EffectiveFrom`   | `date`          | `UNIQUE`, `NOT NULL`                                                  | Data początkowa obowiązywania parametrów fabryki                       |
| `EffectiveTo`     | `date`          | `NULL`, `CHECK (EffectiveTo IS NULL OR EffectiveTo >= EffectiveFrom)` | Data końcowa obowiązywania (`NULL` dla aktualnie obowiązującej stawki) |
| `DailyWorkHours`  | `decimal(6,2)`  | `NOT NULL`, `CHECK (DailyWorkHours > 0)`                              | Łączna dzienna liczba roboczogodzin dostępnych w fabryce               |
| `HourlyLaborRate` | `decimal(19,2)` | `NOT NULL`, `CHECK (HourlyLaborRate > 0)`                             | Stawka kosztowa za jedną roboczogodzinę                                |

---

### 6. Customers

Rejestr klientów sklepu – zarówno klientów indywidualnych, jak i firm.

- **Kod DDL:**

```sql
CREATE TABLE Customers (
    CustomerID int  NOT NULL,
    CustomerType nvarchar(15)  NOT NULL,
    CustomerName nvarchar(30)  NOT NULL,
    NIP varchar(10)  NULL,
    Address nvarchar(50)  NOT NULL,
    PhoneNumber varchar(20)  NOT NULL,
    Email nvarchar(50)  NOT NULL,
    CONSTRAINT Customers_pk PRIMARY KEY  (CustomerID),
    CONSTRAINT Customers_Email_uq UNIQUE (Email),
    CONSTRAINT Customers_Type_ck CHECK (CustomerType IN (N'Indywidualny', N'Firma')),
    CONSTRAINT Customers_NIP_ck CHECK (
        (CustomerType = N'Firma' AND NIP LIKE '[0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9]')
        OR
        (CustomerType = N'Indywidualny' AND (NIP IS NULL OR NIP LIKE '[0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9]'))
    )
);
```

- **Opis atrybutów:**

| Nazwa atrybutu | Typ danych     | Warunki integralności                                                                               | Opis / Znaczenie                                              |
| :------------- | :------------- | :-------------------------------------------------------------------------------------------------- | :------------------------------------------------------------ |
| `CustomerID`   | `int`          | `PRIMARY KEY`, `NOT NULL`                                                                           | Unikalny identyfikator klienta w systemie                     |
| `CustomerType` | `nvarchar(15)` | `NOT NULL`, `CHECK (CustomerType IN (N'Indywidualny', N'Firma'))`                                   | Typ klienta ("Indywidualny", "Firma")                         |
| `CustomerName` | `nvarchar(30)` | `NOT NULL`                                                                                          | Imię i nazwisko klienta lub pełna nazwa firmy                 |
| `NIP`          | `varchar(10)`  | `NULL`, `CHECK` (10 cyfr obowiązkowe dla `Firma`, opcjonalne `NULL` lub 10 cyfr dla `Indywidualny`) | Numer NIP (wymagany dla firm, opcjonalny dla osób prywatnych) |
| `Address`      | `nvarchar(50)` | `NOT NULL`                                                                                          | Adres do wysyłki                                              |
| `PhoneNumber`  | `varchar(20)`  | `NOT NULL`                                                                                          | Numer telefonu kontaktowego                                   |
| `Email`        | `nvarchar(50)` | `UNIQUE`, `NOT NULL`                                                                                | Adres e-mail do powiadomień i faktur                          |

---

### 7. Shippers

Lista przewoźników realizujących dostawy zamówionych mebli.

- **Kod DDL:**

```sql
CREATE TABLE Shippers (
    ShipperID int  NOT NULL,
    CompanyName nvarchar(30)  NOT NULL,
    CONSTRAINT Shippers_pk PRIMARY KEY  (ShipperID),
    CONSTRAINT Shippers_CompanyName_uq UNIQUE (CompanyName)
);
```

- **Opis atrybutów:**

| Nazwa atrybutu | Typ danych     | Warunki integralności     | Opis / Znaczenie                   |
| :------------- | :------------- | :------------------------ | :--------------------------------- |
| `ShipperID`    | `int`          | `PRIMARY KEY`, `NOT NULL` | Unikalny identyfikator przewoźnika |
| `CompanyName`  | `nvarchar(30)` | `UNIQUE`, `NOT NULL`      | Nazwa przewoźnika                  |

---

### 8. Orders

Tabela zamówień złożonych przez klientów. Przechowuje kluczowe daty, status realizacji oraz przyznany rabat.

- **Kod DDL:**

```sql
CREATE TABLE Orders (
    OrderID int  NOT NULL,
    CustomerID int  NOT NULL,
    ShipperID int  NOT NULL,
    Discount decimal(3,2)  NOT NULL,
    OrderDate date  NOT NULL,
    RequiredDate date  NOT NULL,
    ShippedDate date  NULL,
    OrderStatus nvarchar(20)  NOT NULL,
    CONSTRAINT Orders_pk PRIMARY KEY  (OrderID),
    CONSTRAINT Orders_Discount_ck CHECK (Discount >= 0 AND Discount < 1),
    CONSTRAINT Orders_Dates_ck CHECK (
        RequiredDate >= OrderDate
        AND (ShippedDate IS NULL OR ShippedDate >= OrderDate)
    ),
    CONSTRAINT Orders_Status_ck CHECK (
        OrderStatus IN (
            N'Nowe',
            N'Do opłacenia',
            N'Opłacone',
            N'W produkcji',
            N'Gotowe do wysyłki',
            N'Wysłane',
            N'Zrealizowane',
            N'Anulowane'
        )
    )
);

ALTER TABLE Orders ADD CONSTRAINT Orders_Customers
    FOREIGN KEY (CustomerID)
    REFERENCES Customers (CustomerID);

ALTER TABLE Orders ADD CONSTRAINT Shippers_Orders
    FOREIGN KEY (ShipperID)
    REFERENCES Shippers (ShipperID);
```

- **Opis atrybutów:**

| Nazwa atrybutu | Typ danych     | Warunki integralności                                                                                                                                         | Opis / Znaczenie                                                         |
| :------------- | :------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------ | :----------------------------------------------------------------------- |
| `OrderID`      | `int`          | `PRIMARY KEY`, `NOT NULL`                                                                                                                                     | Unikalny identyfikator zamówienia                                        |
| `CustomerID`   | `int`          | `FOREIGN KEY`, `NOT NULL`                                                                                                                                     | Identyfikator klienta zamawiającego `Customers`                          |
| `ShipperID`    | `int`          | `FOREIGN KEY`, `NOT NULL`                                                                                                                                     | Identyfikator wybranego przewoźnika `Shippers`                           |
| `Discount`     | `decimal(3,2)` | `NOT NULL`, `CHECK (Discount >= 0 AND Discount < 1)`                                                                                                          | Wartość rabatu w przedziale [0, 1)                                       |
| `OrderDate`    | `date`         | `NOT NULL`                                                                                                                                                    | Data złożenia zamówienia                                                 |
| `RequiredDate` | `date`         | `NOT NULL`, `CHECK (RequiredDate >= OrderDate)`                                                                                                               | Termin realizacji oczekiwany przez klienta                               |
| `ShippedDate`  | `date`         | `NULL`, `CHECK (ShippedDate IS NULL OR ShippedDate >= OrderDate)`                                                                                             | Rzeczywista data wysyłki zamówienia do klienta                           |
| `OrderStatus`  | `nvarchar(20)` | `NOT NULL`, `CHECK (OrderStatus IN (N'Nowe', N'Do opłacenia', N'Opłacone', N'W produkcji', N'Gotowe do wysyłki', N'Wysłane', N'Zrealizowane', N'Anulowane'))` | Status zamówienia (np. "Nowe", "W produkcji", "Wysłane", "Zrealizowane") |

---

### 9. OrderDetails

Tabela pozycji zamówień łącząca zamówienia z kupowanymi produktami.

- **Kod DDL:**

```sql
CREATE TABLE OrderDetails (
    OrderID int  NOT NULL,
    ProductID int  NOT NULL,
    Quantity int  NOT NULL,
    UnitPrice decimal(19,2)  NOT NULL,
    CONSTRAINT OrderDetails_pk PRIMARY KEY  (OrderID,ProductID),
    CONSTRAINT OrderDetails_Quantity_ck CHECK (Quantity > 0),
    CONSTRAINT OrderDetails_UnitPrice_ck CHECK (UnitPrice > 0)
);

ALTER TABLE OrderDetails ADD CONSTRAINT Orders_OrderDetails
    FOREIGN KEY (OrderID)
    REFERENCES Orders (OrderID);

ALTER TABLE OrderDetails ADD CONSTRAINT Products_OrderDetails
    FOREIGN KEY (ProductID)
    REFERENCES Products (ProductID);
```

- **Opis atrybutów:**

| Nazwa atrybutu | Typ danych      | Warunki integralności                    | Opis / Znaczenie                                         |
| :------------- | :-------------- | :--------------------------------------- | :------------------------------------------------------- |
| `OrderID`      | `int`           | `PRIMARY KEY`, `FOREIGN KEY`, `NOT NULL` | Identyfikator zamówienia `Orders`                        |
| `ProductID`    | `int`           | `PRIMARY KEY`, `FOREIGN KEY`, `NOT NULL` | Identyfikator produktu `Products`                        |
| `Quantity`     | `int`           | `NOT NULL`, `CHECK (Quantity > 0)`       | Zamówiona liczba sztuk produktu                          |
| `UnitPrice`    | `decimal(19,2)` | `NOT NULL`, `CHECK (UnitPrice > 0)`      | Cena jednostkowa produktu w chwili składania zamówienia. |

---

### 10. Payments

Ewidencja wpłat i płatności internetowych powiązanych z zamówieniami.

- **Kod DDL:**

```sql
CREATE TABLE Payments (
    PaymentID uniqueidentifier  NOT NULL,
    OrderID int  NOT NULL,
    Amount decimal(19,2)  NOT NULL,
    PaymentMethod nvarchar(15)  NULL,
    PaymentDate date  NULL,
    CONSTRAINT Payments_pk PRIMARY KEY  (PaymentID),
    CONSTRAINT Payments_Amount_ck CHECK (Amount > 0)
);

ALTER TABLE Payments ADD CONSTRAINT Orders_Payments
    FOREIGN KEY (OrderID)
    REFERENCES Orders (OrderID);
```

- **Opis atrybutów:**

| Nazwa atrybutu  | Typ danych         | Warunki integralności            | Opis / Znaczenie                             |
| :-------------- | :----------------- | :------------------------------- | :------------------------------------------- |
| `PaymentID`     | `uniqueidentifier` | `PRIMARY KEY`, `NOT NULL`        | Unikalny identyfikator płatności             |
| `OrderID`       | `int`              | `FOREIGN KEY`, `NOT NULL`        | Identyfikator opłacanego zamówienia `Orders` |
| `Amount`        | `decimal(19,2)`    | `NOT NULL`, `CHECK (Amount > 0)` | Zarejestrowana kwota transakcji              |
| `PaymentMethod` | `nvarchar(15)`     | `NULL`                           | Metoda płatności (np. "Karta", "BLIK")       |
| `PaymentDate`   | `date`             | `NULL`                           | Data zaksięgowania płatności                 |

---

### 11. PlannedProduction

Harmonogram dziennych partii produkcyjnych poszczególnych produktów wraz z odniesieniem do obowiązujących mocy przerobowych (`FactoryCapacity`) i utrwalonym kosztem wytworzenia partii. Jedna dzienna partia dla produktu w danym dniu może zostać rozdzielona na wiele zamówień lub na magazyn za pośrednictwem tabeli `ProductionAllocation`.

- **Kod DDL:**

```sql
CREATE TABLE PlannedProduction (
    ProductionID int  NOT NULL,
    ProductID int  NOT NULL,
    CapacityID int  NOT NULL,
    Quantity int  NOT NULL,
    ProductionCost decimal(19,2)  NOT NULL,
    ProductionDate date  NOT NULL,
    CONSTRAINT PlannedProduction_pk PRIMARY KEY  (ProductionID),
    CONSTRAINT PlannedProduction_Product_uq UNIQUE (ProductionID,ProductID),
    CONSTRAINT PlannedProduction_ProductDate_uq UNIQUE (ProductID,ProductionDate),
    CONSTRAINT PlannedProduction_Quantity_ck CHECK (Quantity > 0),
    CONSTRAINT PlannedProduction_Cost_ck CHECK (ProductionCost >= 0)
);

ALTER TABLE PlannedProduction ADD CONSTRAINT PlannedProduction_FactoryCapacity
    FOREIGN KEY (CapacityID)
    REFERENCES FactoryCapacity (CapacityID);

ALTER TABLE PlannedProduction ADD CONSTRAINT PlannedProduction_Products
    FOREIGN KEY (ProductID)
    REFERENCES Products (ProductID);
```

- **Opis atrybutów:**

| Nazwa atrybutu   | Typ danych      | Warunki integralności                                           | Opis / Znaczenie                                                       |
| :--------------- | :-------------- | :-------------------------------------------------------------- | :--------------------------------------------------------------------- |
| `ProductionID`   | `int`           | `PRIMARY KEY`, `UNIQUE (ProductionID, ProductID)`, `NOT NULL`   | Unikalny identyfikator dziennej partii produkcyjnej                    |
| `ProductID`      | `int`           | `FOREIGN KEY`, `UNIQUE (ProductID, ProductionDate)`, `NOT NULL` | Identyfikator produktu z tabeli `Products`                             |
| `CapacityID`     | `int`           | `FOREIGN KEY`, `NOT NULL`                                       | Odniesienie do parametrów mocy przerobowych z tabeli `FactoryCapacity` |
| `Quantity`       | `int`           | `NOT NULL`, `CHECK (Quantity > 0)`                              | Łączna liczba sztuk produktu zaplanowana w tej dziennej partii         |
| `ProductionCost` | `decimal(19,2)` | `NOT NULL`, `CHECK (ProductionCost >= 0)`                       | Całkowity historyczny koszt wyprodukowania danej partii                |
| `ProductionDate` | `date`          | `NOT NULL`, `UNIQUE (ProductID, ProductionDate)`                | Data realizacji dziennej partii produkcyjnej                           |

---

### 12. ProductionAllocation

Tabela przypisująca zaplanowane i wyprodukowane partie z harmonogramu produkcji do konkretnych pozycji zamówień albo na magazyn oraz przechowująca bieżący status realizacji każdego przydziału.

- **Kod DDL:**

```sql
CREATE TABLE ProductionAllocation (
    AllocationID int  NOT NULL,
    ProductionID int  NOT NULL,
    OrderID int  NULL,
    ProductID int  NOT NULL,
    Quantity int  NOT NULL,
    Status nvarchar(20)  NOT NULL,
    CONSTRAINT ProductionAllocation_pk PRIMARY KEY  (AllocationID),
    CONSTRAINT ProductionAllocation_Quantity_ck CHECK (Quantity > 0),
    CONSTRAINT ProductionAllocation_Status_ck CHECK (
        Status IN (
            N'Zaplanowane',
            N'W realizacji',
            N'Wyprodukowane',
            N'Awaria',
            N'Anulowane'
        )
    )
);

ALTER TABLE ProductionAllocation ADD CONSTRAINT OrderDetails_ProductionAllocation
    FOREIGN KEY (OrderID,ProductID)
    REFERENCES OrderDetails (OrderID,ProductID);

ALTER TABLE ProductionAllocation ADD CONSTRAINT ProductionAllocation_PlannedProduction
    FOREIGN KEY (ProductionID,ProductID)
    REFERENCES PlannedProduction (ProductionID,ProductID);
```

- **Opis atrybutów:**

| Nazwa atrybutu | Typ danych     | Warunki integralności                                                                                        | Opis / Znaczenie                                                                |
| :------------- | :------------- | :----------------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------------------ |
| `AllocationID` | `int`          | `PRIMARY KEY`, `NOT NULL`                                                                                    | Unikalny identyfikator alokacji produkcyjnej                                    |
| `ProductionID` | `int`          | `FOREIGN KEY (ProductionID, ProductID)`, `NOT NULL`                                                          | Identyfikator partii dziennej z tabeli `PlannedProduction`                      |
| `OrderID`      | `int`          | `FOREIGN KEY (OrderID, ProductID)`, `NULL`                                                                   | Opcjonalny identyfikator zamówienia (`NULL` oznacza produkcję na magazyn)       |
| `ProductID`    | `int`          | `FOREIGN KEY (ProductionID, ProductID)`, `FOREIGN KEY (OrderID, ProductID)`, `NOT NULL`                      | Identyfikator produktu zapewniający spójność między partią a pozycją zamówienia |
| `Quantity`     | `int`          | `NOT NULL`, `CHECK (Quantity > 0)`                                                                           | Liczba sztuk produktu przypisana w ramach tej alokacji                          |
| `Status`       | `nvarchar(20)` | `NOT NULL`, `CHECK (Status IN (N'Zaplanowane', N'W realizacji', N'Wyprodukowane', N'Awaria', N'Anulowane'))` | Stan realizacji alokacji                                                        |

---

## Generowanie danych

Do wygenerowania danych wykorzystany został model językowy Gemini Carbon z promptem:
Wygeneruj co najmniej 2000 historycznych rekordów dla firmy produkującej meble dla bazy danych o takiej budowie <załączono plik>

# 3. Widoki, procedury/funkcje, triggery

## Widoki

### 1. Aktualny koszt jednostkowy, czas wytworzenia i marża produktu

Dla każdego produktu wylicza aktualny koszt części, wymagany czas pracy, koszt robocizny według bieżącej stawki, łączny koszt wytworzenia jednej sztuki oraz aktualną marżę względem ceny katalogowej.

### 2. Bieżące stany magazynowe i produkcja zaplanowana

Dynamicznie pokazuje dla każdego produktu liczbę wolnych gotowych sztuk w magazynie, liczbę sztuk zaplanowanych i w trakcie produkcji (z podziałem na zamówienia oraz magazyn) oraz odchylenie od docelowego stanu magazynowego.

### 3. Dzienne obłożenie mocy przerobowych fabryki

Zestawia dla każdego dnia obowiązujący limit roboczogodzin z sumą zaplanowanego obciążenia, pokazując liczbę wolnych godzin oraz procent wykorzystania mocy fabryki.

### 4. Plan wytworzenia produktów i monitoring awarii

Prezentuje harmonogram produkcji z podziałem na okresy czasu (rok, kwartał, miesiąc, tydzień), przeznaczenie poszczególnych partii (konkretne zamówienie lub magazyn) oraz ich status, ze szczególnym wyróżnieniem zleceń o statusie "Awaria" wymagających reakcji planisty.

### 5. Koszty produkcji jednostkowe i grup produktów

Agreguje utrwalone koszty produkcji oraz jej wyniki według kategorii, konkretnych produktów i przedziałów czasu (rok, kwartał, miesiąc, tydzień). Zwraca łączny koszt produkcji, liczbę sztuk sprawnych, liczbę sztuk utraconych w wyniku awarii oraz rzeczywisty średni koszt jednostkowy.

### 6. Sprzedaż względem kosztów grup produktów

Zestawia dla zarządu przychody netto ze sprzedaży poszczególnych kategorii mebli (z nieanulowanych zamówień po uwzględnieniu rabatów) z kosztami ich produkcji w ujęciu tygodniowym i miesięcznym, wyliczając marżę brutto.

### 7. Historia zamówień klientów, rabatów i rozliczeń

Udostępnia pełną historię zamówień klientów wraz z kluczowymi datami, wartością przed i po rabacie, przyznanym rabatem, sumą zaksięgowanych wpłat, saldem do zapłaty oraz bieżącym statusem zamówienia.

## Procedury/funkcje

### 1. Złożenie zamówienia z rezerwacją magazynu i planowaniem produkcji

Obsługuje przyjęcie nowego zamówienia: rezerwuje dostępne sztuki z wolnego magazynu, a dla brakujących produktów przejmuje zaplanowaną produkcję magazynową lub planuje nowe partie w ramach wolnych dziennych mocy przerobowych. Jeśli realizacja mieści się w oczekiwanym terminie dostawy, zatwierdza zamówienie; w przeciwnym razie odrzuca je i informuje o najwcześniejszym możliwym terminie realizacji.

### 2. Planowanie produkcji na magazyn

Wylicza niedobór aktywnych produktów względem docelowego poziomu zapasów (z uwzględnieniem już zaplanowanej produkcji na magazyn) i rozkłada brakujące sztuki na najbliższe dni z wolnymi mocami przerobowymi.

### 3. Zgłoszenie awarii z automatycznym przeplanowaniem

Rejestruje awarię całej partii lub jej części bez utraty informacji o pierwotnym koszcie i wielkości produkcji. Jeśli awaria dotyczyła zamówienia i włączono automatyczne przeplanowanie, próbuje pokryć brak z wolnego magazynu lub zaplanować produkcję zastępczą na najbliższe wolne dni, informując o dotrzymaniu terminu dostawy.

### 4. Uruchomienie i dzienne rozliczenie produkcji

Pozwala planiście jednym wywołaniem rozpocząć zaplanowaną produkcję na dany dzień lub zamknąć ukończony dzień roboczy, zasilając wolny magazyn oraz aktualizując statusy gotowych zamówień.

### 5. Rejestracja i księgowanie płatności

Wylicza kwotę pozostałą do zapłaty po uwzględnieniu rabatu, blokuje nadpłaty oraz wpłaty do zamówień anulowanych, a następnie księguje płatność.

### 6. Wysyłka zamówienia

Weryfikuje gotowość zamówienia oraz rozliczenie płatności, zapisuje datę wysyłki, opcjonalnie aktualizuje przewoźnika i zmienia status zamówienia na "Wysłane" lub "Zrealizowane".

### 7. Przyznanie rabatu

Pozwala sprzedawcy przyznać lub skorygować rabat dla zamówienia przed jego opłaceniem i wysyłką, z jednoczesnym przeliczeniem kwoty oczekującej płatności.

## Triggery

### 1. Sprawdzanie mocy przerobowych i kosztów

- Weryfikuje poprawność przypisanych parametrów mocy fabryki dla danego dnia i blokuje planowanie produkcji produktów wycofanych ze sprzedaży.
- Pilnuje, aby łączny czas zaplanowanej produkcji nie przekraczał dziennego limitu roboczogodzin fabryki.
- Automatycznie wylicza i utrwala historyczny koszt partii na podstawie bieżących cen części oraz stawki robocizny, chroniąc dane historyczne przed późniejszymi zmianami cennika.

### 2. Kontrola wielkości alokacji produkcji

- Pilnuje, aby suma przydziałów nie przekroczyła całkowitej wielkości zaplanowanej partii ani zamówionej liczby sztuk.
- Blokuje przypisywanie produkcji do zamówień anulowanych.

### 3. Kontrola statusów zamówień

- Blokuje rozpoczęcie produkcji dla nieopłaconych zamówień klientów indywidualnych (dla klientów typu "Firma" produkcja może ruszyć bez przedpłaty).
- Automatycznie synchronizuje status zamówienia z postępem przypisanej produkcji (przejście w realizację, skompletowanie wszystkich pozycji do wysyłki oraz utrzymanie statusu w toku w przypadku awarii).

### 4. Automatyczne zaznaczanie opłaconych zamówień

- Blokuje rejestrowanie płatności do zamówień anulowanych oraz z datą wcześniejszą niż data złożenia zamówienia.
- Po zaksięgowaniu wpłat pokrywających pełną wartość zamówienia (po rabacie) automatycznie zmienia status zamówienia na "Opłacone".

### 5. Ochrona danych historycznych

- Blokuje dodawanie do zamówień produktów wycofanych oraz modyfikowanie pozycji w zamówieniach zamkniętych ("Wysłane", "Zrealizowane", "Anulowane").
- Automatycznie utrwala bieżącą cenę katalogową produktu w pozycji zamówienia w chwili jego złożenia.

### 6. Obsługa anulowań i wysyłek

- Przy anulowaniu zamówienia automatycznie zwalnia przypisane alokacje — sztuki wyprodukowane lub w trakcie realizacji przekierowuje na magazyn, a przyszłe zaplanowane zlecenia anuluje lub przenosi na magazyn.
- Przed oznaczeniem zamówienia jako wysłane weryfikuje podanie daty wysyłki, rozliczenie płatności (lub typ klienta "Firma") oraz brak niezrealizowanych lub uszkodzonych partii produkcyjnych.
