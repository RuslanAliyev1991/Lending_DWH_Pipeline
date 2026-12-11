-- CREATE TABLE branches (
--     id           BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
--     branch_code  VARCHAR(10)  NOT NULL UNIQUE,
--     branch_name  VARCHAR(50)  NOT NULL,
--     city         VARCHAR(50)  NOT NULL,
--     created_at   TIMESTAMP DEFAULT now(),
--     updated_at   TIMESTAMP DEFAULT now()
-- );

-- CREATE TABLE loan_products (
--     id               BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
--     product_name     VARCHAR(50)   NOT NULL UNIQUE,
--     min_interest     NUMERIC(5,2)  NOT NULL,
--     max_interest     NUMERIC(5,2)  NOT NULL,
--     commission_pct   NUMERIC(4,2)  NOT NULL CHECK (commission_pct >= 0),
--     min_amount       NUMERIC(12,2) NOT NULL,
--     max_amount       NUMERIC(12,2) NOT NULL,
--     min_term_months  INTEGER       NOT NULL,
--     max_term_months  INTEGER       NOT NULL,
--     is_active        BOOLEAN       NOT NULL DEFAULT true,
--     created_at       TIMESTAMP DEFAULT now(),
--     updated_at       TIMESTAMP DEFAULT now(),
    
--  CHECK (min_interest > 0 AND min_interest <= max_interest),
-- 	CHECK (min_amount > 0 AND min_amount <= max_amount),
-- 	CHECK (min_term_months > 0 AND min_term_months <= max_term_months)
-- );

-- CREATE TABLE customers (
--     id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
--     pin_code        VARCHAR(7)    NOT NULL UNIQUE,
--     id_card         VARCHAR(20)   NOT NULL UNIQUE,
--     full_name       VARCHAR(100)  NOT NULL,
--     birth_date      DATE          NOT NULL,
--     phone           VARCHAR(20)   NOT NULL,
--     city            VARCHAR(50)   NOT NULL,
--     home_address    VARCHAR(200)  NOT NULL,
--     workplace       VARCHAR(100)  NOT NULL,
--     monthly_income  NUMERIC(12,2) NOT NULL,
--     created_at      TIMESTAMP DEFAULT now(),
--     updated_at      TIMESTAMP DEFAULT now()
-- );

-- CREATE TABLE loans (
--     id               BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
--     loan_number      VARCHAR(20)   NOT NULL UNIQUE,
--     customer_id      BIGINT        NOT NULL REFERENCES customers(id),
--     branch_id        BIGINT        NOT NULL REFERENCES branches(id),
--     loan_product_id  BIGINT        NOT NULL REFERENCES loan_products(id),
--     amount           NUMERIC(12,2) NOT NULL CHECK (amount > 0),
--     interest_rate    NUMERIC(5,2)  NOT NULL CHECK (interest_rate > 0),
--     term_months      INTEGER       NOT NULL CHECK (term_months > 0),
--     agreement_date   DATE          NOT NULL,
--     status           VARCHAR(20)   NOT NULL CHECK (status IN ('active','overdue','closed','written_off')),
--     created_at       TIMESTAMP DEFAULT now(),
--     updated_at       TIMESTAMP DEFAULT now()
-- );

-- CREATE TABLE payments (
--     id                     BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
--     loan_id                BIGINT        NOT NULL REFERENCES loans(id),
--     payment_date           DATE          NOT NULL,
--     payment_amount         NUMERIC(12,2) NOT NULL CHECK (payment_amount > 0),
--     balance_after_payment  NUMERIC(12,2) NOT NULL,
--     created_at             TIMESTAMP DEFAULT now()
-- );

-- -- FK joinleri ucun
-- CREATE INDEX idx_loans_customer  ON loans(customer_id);
-- CREATE INDEX idx_loans_branch    ON loans(branch_id);
-- CREATE INDEX idx_loans_product   ON loans(loan_product_id);
-- CREATE INDEX idx_payments_loan   ON payments(loan_id);

-- -- incremental extract ucun
-- CREATE INDEX idx_customers_upd   ON customers(updated_at);
-- CREATE INDEX idx_loans_upd       ON loans(updated_at);
-- CREATE INDEX idx_payments_crt    ON payments(created_at);



-- INSERT INTO branches (branch_code, branch_name, city) VALUES
--     ('BKM', 'Bakı Mərkəz filialı',   'Bakı'),
--     ('BKN', 'Bakı Nərimanov filialı', 'Bakı'),
--     ('SMQ', 'Sumqayıt filialı',       'Sumqayıt'),
--     ('GNC', 'Gəncə filialı',          'Gəncə'),
--     ('LNK', 'Lənkəran filialı',       'Lənkəran');

-- INSERT INTO loan_products
--     (product_name, min_interest, max_interest, commission_pct,
--      min_amount, max_amount, min_term_months, max_term_months, is_active)
-- VALUES
--     ('İstehlak krediti',          18.00, 28.00, 1.50,   300.00,  20000.00,  6, 36, true),
--     ('Biznes krediti',            16.00, 24.00, 2.00,  5000.00, 100000.00, 12, 60, true),
--     ('Kənd təsərrüfatı krediti',  14.00, 22.00, 1.00,  1000.00,  50000.00,  6, 48, true),
--     ('Ekspress mikrokredit',      24.00, 36.00, 0.00,   100.00,   3000.00,  3, 12, true),
--     ('Qızıl girovlu kredit',      20.00, 30.00, 0.50,   200.00,  15000.00,  3, 24, false);