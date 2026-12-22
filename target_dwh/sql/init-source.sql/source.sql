ALTER DATABASE target_dwh_db SET timezone TO 'Asia/Baku';

-- SCD Type-1
CREATE TABLE dim_branch (
    branch_sk    BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    branch_id    BIGINT NOT NULL UNIQUE,
    branch_code  VARCHAR(10)  NOT NULL,
    branch_name  VARCHAR(50)  NOT NULL,
    city_name    VARCHAR(50)  NOT NULL,
    region       VARCHAR(50)  NOT NULL,
    dwh_inserted_at   TIMESTAMP DEFAULT now(),
    dwh_updated_at   TIMESTAMP DEFAULT now()
);

-- SCD Type-2
CREATE TABLE dim_customer (
    customer_sk     BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id     BIGINT NOT NULL,
    pin_code        VARCHAR(7)    NOT NULL,
    id_card         VARCHAR(20)   NOT NULL,
    full_name       VARCHAR(100)  NOT NULL,
    birth_date      DATE          NOT NULL,
    phone           VARCHAR(20)   NOT NULL,
    city_name       VARCHAR(50)  NOT NULL,
    region          VARCHAR(50)  NOT NULL,
    home_address    VARCHAR(200)  NOT NULL,
    workplace       VARCHAR(100)  NOT NULL,
    monthly_income  NUMERIC(12,2) NOT NULL,
    dwh_inserted_at      TIMESTAMP DEFAULT now(),
    dwh_updated_at      TIMESTAMP DEFAULT now(),
    valid_from      DATE NOT NULL DEFAULT now(),
    valid_to        DATE NOT NULL DEFAULT DATE('9999-12-31'),
    is_current      BOOLEAN NOT NULL DEFAULT true
);

-- SCD Type-3
CREATE TABLE dim_loan_product (
    loan_product_sk         BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    loan_product_id         BIGINT NOT NULL UNIQUE,
    product_name            VARCHAR(50)   NOT NULL UNIQUE,
    category_name           VARCHAR(50)   NOT NULL,
    category_description    VARCHAR(100),
    current_min_interest    NUMERIC(5,2)  NOT NULL,
    current_max_interest    NUMERIC(5,2)  NOT NULL,
    previous_min_interest   NUMERIC(5,2),
    previous_max_interest   NUMERIC(5,2),
    interest_changed_date   DATE,
    commission_pct          NUMERIC(4,2)  NOT NULL,
    min_amount              NUMERIC(12,2) NOT NULL,
    max_amount              NUMERIC(12,2) NOT NULL,
    min_term_months         INTEGER       NOT NULL,
    max_term_months         INTEGER       NOT NULL,
    is_active               BOOLEAN       NOT NULL DEFAULT true,
    dwh_inserted_at      TIMESTAMP DEFAULT now(),
    dwh_updated_at      TIMESTAMP DEFAULT now()
);

CREATE TABLE dim_date (
    date_key      INTEGER     PRIMARY KEY,          -- 20261211
    full_date     DATE        NOT NULL UNIQUE,
    year          SMALLINT    NOT NULL,
    quarter       SMALLINT    NOT NULL,
    month         SMALLINT    NOT NULL,
    month_name    VARCHAR(20) NOT NULL,
    day_of_month  SMALLINT    NOT NULL,
    day_of_week   SMALLINT    NOT NULL,         -- 1 = bazar ertəsi ... 7 = bazar
    day_name      VARCHAR(20) NOT NULL,
    week_of_year  SMALLINT    NOT NULL,
    is_weekend    BOOLEAN     NOT NULL
);

CREATE TABLE fact_loan (
    loan_id          BIGINT        PRIMARY KEY,
    loan_number      VARCHAR(20)   NOT NULL UNIQUE,
    customer_sk      BIGINT        NOT NULL REFERENCES dim_customer(customer_sk),
    branch_sk        BIGINT        NOT NULL REFERENCES dim_branch(branch_sk),
    loan_product_sk  BIGINT        NOT NULL REFERENCES dim_loan_product(loan_product_sk),
    amount           NUMERIC(12,2) NOT NULL,
    interest_rate    NUMERIC(5,2)  NOT NULL,
    term_months      INTEGER       NOT NULL,
    agreement_date_key INTEGER  NOT NULL  REFERENCES dim_date(date_key),
    status           VARCHAR(20)   NOT NULL,
    dwh_inserted_at      TIMESTAMP DEFAULT now(),
    dwh_updated_at      TIMESTAMP DEFAULT now()
);

CREATE TABLE fact_payment (
    payment_id             BIGINT        PRIMARY KEY,
    loan_number            VARCHAR(20)   NOT NULL,
    customer_sk            BIGINT        NOT NULL REFERENCES dim_customer(customer_sk),
    branch_sk              BIGINT        NOT NULL REFERENCES dim_branch(branch_sk),
    loan_product_sk        BIGINT        NOT NULL REFERENCES dim_loan_product(loan_product_sk),
    payment_date_key       INTEGER NOT NULL REFERENCES dim_date(date_key),
    payment_amount         NUMERIC(12,2) NOT NULL,
    balance_after_payment  NUMERIC(12,2) NOT NULL,
    dwh_inserted_at      TIMESTAMP DEFAULT now()
);

-- fact_payment
CREATE INDEX idx_fact_payment_customer ON fact_payment(customer_sk);
CREATE INDEX idx_fact_payment_branch   ON fact_payment(branch_sk);
CREATE INDEX idx_fact_payment_product  ON fact_payment(loan_product_sk);
CREATE INDEX idx_fact_payment_date     ON fact_payment(payment_date_key);

-- fact_loan
CREATE INDEX idx_fact_loan_customer ON fact_loan(customer_sk);
CREATE INDEX idx_fact_loan_branch   ON fact_loan(branch_sk);
CREATE INDEX idx_fact_loan_product  ON fact_loan(loan_product_sk);
CREATE INDEX idx_fact_loan_date     ON fact_loan(agreement_date_key);

-- customer
CREATE INDEX idx_dim_customer_current  ON dim_customer(customer_id, is_current);

-- insert to dim_date:
INSERT INTO dim_date
SELECT
    TO_CHAR(d, 'YYYYMMDD')::INT,
    d::DATE,
    EXTRACT(YEAR    FROM d)::INT,
    EXTRACT(QUARTER FROM d)::INT,
    EXTRACT(MONTH   FROM d)::INT,
    (ARRAY['Yanvar','Fevral','Mart','Aprel','May','İyun','İyul',
           'Avqust','Sentyabr','Oktyabr','Noyabr','Dekabr'])[EXTRACT(MONTH FROM d)::INT],
    EXTRACT(DAY     FROM d)::INT,
    EXTRACT(ISODOW  FROM d)::INT,
    (ARRAY['Bazar ertəsi','Çərşənbə axşamı','Çərşənbə','Cümə axşamı',
           'Cümə','Şənbə','Bazar'])[EXTRACT(ISODOW FROM d)::INT],
    EXTRACT(WEEK    FROM d)::INT,
    EXTRACT(ISODOW  FROM d) IN (6, 7)
FROM generate_series('2020-01-01'::DATE, '2030-12-31'::DATE, INTERVAL '1 day') AS d;