-- Projekt: Podstawy Baz Danych 2026/2027 - Zespół 1
-- Autorzy: Wiktor Jabrzyk, Jakub Kałużny, Karol Jabłoński
use u_kjablons
-- tables
-- Table: Categories
CREATE TABLE Categories (
    CategoryID int  NOT NULL,
    CategoryName nvarchar(30)  NOT NULL,
    CategoryDescription nvarchar(255)  NOT NULL,
    CONSTRAINT Categories_pk PRIMARY KEY  (CategoryID),
    CONSTRAINT Categories_CategoryName_uq UNIQUE (CategoryName)
);

-- Table: Customers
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

-- Table: FactoryCapacity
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

-- Table: NeededParts
CREATE TABLE NeededParts (
    PartID int  NOT NULL,
    ProductID int  NOT NULL,
    Quantity int  NOT NULL,
    CONSTRAINT NeededParts_pk PRIMARY KEY  (ProductID,PartID),
    CONSTRAINT NeededParts_Quantity_ck CHECK (Quantity > 0)
);

-- Table: OrderDetails
CREATE TABLE OrderDetails (
    OrderID int  NOT NULL,
    ProductID int  NOT NULL,
    Quantity int  NOT NULL,
    UnitPrice decimal(19,2)  NOT NULL,
    CONSTRAINT OrderDetails_pk PRIMARY KEY  (OrderID,ProductID),
    CONSTRAINT OrderDetails_Quantity_ck CHECK (Quantity > 0),
    CONSTRAINT OrderDetails_UnitPrice_ck CHECK (UnitPrice > 0)
);

-- Table: Orders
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

-- Table: Parts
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

-- Table: Payments
CREATE TABLE Payments (
    PaymentID uniqueidentifier  NOT NULL,
    OrderID int  NOT NULL,
    Amount decimal(19,2)  NOT NULL,
    PaymentMethod nvarchar(15)  NULL,
    PaymentDate date  NULL,
    CONSTRAINT Payments_pk PRIMARY KEY  (PaymentID),
    CONSTRAINT Payments_Amount_ck CHECK (Amount > 0)
);

-- Table: PlannedProduction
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

-- Table: ProductionAllocation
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

-- Table: Products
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

-- Table: Shippers
CREATE TABLE Shippers (
    ShipperID int  NOT NULL,
    CompanyName nvarchar(30)  NOT NULL,
    CONSTRAINT Shippers_pk PRIMARY KEY  (ShipperID),
    CONSTRAINT Shippers_CompanyName_uq UNIQUE (CompanyName)
);

-- foreign keys
-- Reference: NeededParts_Parts (table: NeededParts)
ALTER TABLE NeededParts ADD CONSTRAINT NeededParts_Parts
    FOREIGN KEY (PartID)
    REFERENCES Parts (PartID);

-- Reference: OrderDetails_ProductionAllocation (table: ProductionAllocation)
ALTER TABLE ProductionAllocation ADD CONSTRAINT OrderDetails_ProductionAllocation
    FOREIGN KEY (OrderID,ProductID)
    REFERENCES OrderDetails (OrderID,ProductID);

-- Reference: Orders_Customers (table: Orders)
ALTER TABLE Orders ADD CONSTRAINT Orders_Customers
    FOREIGN KEY (CustomerID)
    REFERENCES Customers (CustomerID);

-- Reference: Orders_OrderDetails (table: OrderDetails)
ALTER TABLE OrderDetails ADD CONSTRAINT Orders_OrderDetails
    FOREIGN KEY (OrderID)
    REFERENCES Orders (OrderID);

-- Reference: Orders_Payments (table: Payments)
ALTER TABLE Payments ADD CONSTRAINT Orders_Payments
    FOREIGN KEY (OrderID)
    REFERENCES Orders (OrderID);

-- Reference: PlannedProduction_FactoryCapacity (table: PlannedProduction)
ALTER TABLE PlannedProduction ADD CONSTRAINT PlannedProduction_FactoryCapacity
    FOREIGN KEY (CapacityID)
    REFERENCES FactoryCapacity (CapacityID);

-- Reference: PlannedProduction_Products (table: PlannedProduction)
ALTER TABLE PlannedProduction ADD CONSTRAINT PlannedProduction_Products
    FOREIGN KEY (ProductID)
    REFERENCES Products (ProductID);

-- Reference: ProductionAllocation_PlannedProduction (table: ProductionAllocation)
ALTER TABLE ProductionAllocation ADD CONSTRAINT ProductionAllocation_PlannedProduction
    FOREIGN KEY (ProductionID,ProductID)
    REFERENCES PlannedProduction (ProductionID,ProductID);

-- Reference: Products_Categories (table: Products)
ALTER TABLE Products ADD CONSTRAINT Products_Categories
    FOREIGN KEY (CategoryID)
    REFERENCES Categories (CategoryID);

-- Reference: Products_NeededParts (table: NeededParts)
ALTER TABLE NeededParts ADD CONSTRAINT Products_NeededParts
    FOREIGN KEY (ProductID)
    REFERENCES Products (ProductID);

-- Reference: Products_OrderDetails (table: OrderDetails)
ALTER TABLE OrderDetails ADD CONSTRAINT Products_OrderDetails
    FOREIGN KEY (ProductID)
    REFERENCES Products (ProductID);

-- Reference: Shippers_Orders (table: Orders)
ALTER TABLE Orders ADD CONSTRAINT Shippers_Orders
    FOREIGN KEY (ShipperID)
    REFERENCES Shippers (ShipperID);

-- End of file.
