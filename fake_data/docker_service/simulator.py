"""
lending-dwh: OLTP simulyatoru

Kredit proqramını təqlid edir. Hər işə düşəndə bunları edir:
  1. yeni müştərilər yaradır
  2. bəzi müştərilərin məlumatlarını dəyişir        (SCD2 üçün material)
  3. yeni kreditlər verir                           (yalnız aktiv məhsullarla)
  4. ödənişlər yazır, borcu bitən krediti bağlayır
  5. bəzi kreditləri gecikməyə (overdue), nadir hallarda silinməyə (written_off) salır

Quraşdırma:
    pip install psycopg2-binary faker

İşə salmaq:
    python simulator.py              # bir dövr
    python simulator.py --runs 100   # 100 dövr ardıcıl (çox data yaratmaq üçün)

Qoşulma parametrləri environment dəyişənlərindən oxunur
(OLTP_HOST, OLTP_PORT, OLTP_DB, OLTP_USER, OLTP_PASSWORD).
"""
import argparse
import os
import random
import string
import uuid
from datetime import date
from decimal import Decimal, ROUND_HALF_UP

import psycopg2
from faker import Faker

try:
    fake = Faker("az_AZ")
except AttributeError:          # köhnə Faker versiyasında az_AZ yoxdursa
    fake = Faker()

WORKPLACES = ["Dövlət qulluğu", "Özəl sektor", "Fərdi sahibkar", "Kənd təsərrüfatı", "Tikinti", "Ticarət", "Təhsil", "Səhiyyə"]
PHONE_PREFIXES = ["50", "51", "55", "70", "77", "99"]

# ---------- köməkçi funksiyalar ----------

def money(value) -> Decimal:
    """Pulu 2 rəqəmə qədər düzgün yuvarlaqlaşdırır (float istifadə etmirik)."""
    return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def gen_pin() -> str:
    return "".join(random.choices(string.ascii_uppercase + string.digits, k=7))


def gen_id_card() -> str:
    return "AA" + "".join(random.choices(string.digits, k=7))


def gen_phone() -> str:
    return "+994" + random.choice(PHONE_PREFIXES) + "".join(random.choices(string.digits, k=7))


def gen_income() -> Decimal:
    return money(random.randint(400, 5000))


def connect():
    # return psycopg2.connect(
    #     host=os.getenv("OLTP_HOST", "localhost"),
    #     port=int(os.getenv("OLTP_PORT", "5432")),
    #     dbname=os.getenv("OLTP_DB", "oltp"),
    #     user=os.getenv("OLTP_USER", "postgres"),
    #     password=os.getenv("OLTP_PASSWORD", "postgres"),
    # )
    return psycopg2.connect(os.getenv("OLTP_DSN", None))
    


# ---------- 1. yeni müştərilər ----------

def new_customers(cur, n: int, city_ids: list[int]) -> int:
    inserted = 0
    for _ in range(n):
        cur.execute(
            """
            INSERT INTO customers
                (pin_code, id_card, full_name, birth_date, phone,
                 city_id, home_address, workplace, monthly_income)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT DO NOTHING          -- təsadüfən eyni FİN/vəsiqə düşsə, keç
            """,
            (
                gen_pin(),
                gen_id_card(),
                fake.name(),
                fake.date_of_birth(minimum_age=20, maximum_age=70),
                gen_phone(),
                random.choice(city_ids),        # cities cədvəlindən mövcud id
                fake.street_address(),
                random.choice(WORKPLACES),
                gen_income(),
            ),
        )
        inserted += cur.rowcount
    return inserted


# ---------- 2. müştəri dəyişiklikləri (SCD2 üçün) ----------

# Hansı sütun dəyişəndə hansı dəyər yaradılır.
# Sütun adları sabit siyahıdan gəldiyi üçün f-string-də SQL injection riski yoxdur.
# city_id burada yoxdur: ona cities cədvəlindən gələn id-lər lazımdır,
# ona görə update_customers funksiyasının içində əlavə olunur.
CUSTOMER_CHANGES = {
    "home_address": lambda: fake.street_address(),
    "phone": gen_phone,
    "workplace": lambda: random.choice(WORKPLACES),
    "monthly_income": gen_income,
    "id_card": gen_id_card,
}


def update_customers(cur, n: int, city_ids: list[int]) -> int:
    changes = dict(CUSTOMER_CHANGES, city_id=lambda: random.choice(city_ids))

    cur.execute("SELECT id FROM customers ORDER BY random() LIMIT %s", (n,))
    ids = [row[0] for row in cur.fetchall()]
    for customer_id in ids:
        column = random.choice(list(changes))
        value = changes[column]()
        cur.execute(
            f"UPDATE customers SET {column} = %s, updated_at = now() WHERE id = %s",
            (value, customer_id),
        )
    return len(ids)


# ---------- 3. yeni kreditlər ----------

def new_loans(cur, n: int) -> int:
    cur.execute("SELECT id, branch_code FROM branches")
    branches = cur.fetchall()

    cur.execute(
        """
        SELECT id, min_interest, max_interest, min_amount, max_amount,
               min_term_months, max_term_months
        FROM loan_products
        WHERE is_active                       -- passiv məhsulla kredit verilmir
        """
    )
    products = cur.fetchall()

    cur.execute("SELECT id FROM customers ORDER BY random() LIMIT %s", (n,))
    customers = [row[0] for row in cur.fetchall()]

    if not (branches and products and customers):
        return 0

    for customer_id in customers:
        branch_id, branch_code = random.choice(branches)
        p_id, min_rate, max_rate, min_amt, max_amt, min_term, max_term = random.choice(products)

        rate = money(random.uniform(float(min_rate), float(max_rate)))
        amount = money(round(random.uniform(float(min_amt), float(max_amt)), -1))  # 10-a yuvarlaq
        term = random.randint(min_term, max_term)
        loan_number = f"{branch_code}-{date.today():%Y}-{uuid.uuid4().hex[:8].upper()}"

        cur.execute(
            """
            INSERT INTO loans
                (loan_number, customer_id, branch_id, loan_product_id,
                 amount, interest_rate, term_months, agreement_date, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s, CURRENT_DATE, 'active')
            """,
            (loan_number, customer_id, branch_id, p_id, amount, rate, term),
        )
    return len(customers)


# ---------- 4. ödənişlər ----------

def make_payments(cur, n: int) -> int:
    # Hər kredit üçün cari qalıq: son ödənişdən sonrakı qalıq, ödəniş yoxdursa kreditin məbləği
    cur.execute(
        """
        SELECT l.id, l.amount, l.term_months, l.status,
               COALESCE(
                   (SELECT p.balance_after_payment
                    FROM payments p
                    WHERE p.loan_id = l.id
                    ORDER BY p.id DESC
                    LIMIT 1),
                   l.amount
               ) AS balance
        FROM loans l
        WHERE l.status IN ('active', 'overdue')
        ORDER BY random()
        LIMIT %s
        """,
        (n,),
    )
    rows = cur.fetchall()

    for loan_id, amount, term, status, balance in rows:
        # Sadələşdirilmiş qrafik: aylıq hissə = məbləğ / müddət.
        # Müştəri bəzən az, bəzən çox ödəyir. Faiz hissəsi nəzərə alınmır.
        installment = amount / term
        payment = money(min(balance, installment * Decimal(str(random.uniform(0.8, 1.3)))))
        new_balance = balance - payment

        cur.execute(
            """
            INSERT INTO payments (loan_id, payment_date, payment_amount, balance_after_payment)
            VALUES (%s, CURRENT_DATE, %s, %s)
            """,
            (loan_id, payment, new_balance),
        )

        if new_balance <= 0:
            cur.execute(
                "UPDATE loans SET status = 'closed', updated_at = now() WHERE id = %s",
                (loan_id,),
            )
        elif status == "overdue":
            # gecikmiş kredit üzrə ödəniş gəldi, yenidən aktivdir
            cur.execute(
                "UPDATE loans SET status = 'active', updated_at = now() WHERE id = %s",
                (loan_id,),
            )
    return len(rows)


# ---------- 5. status dəyişiklikləri ----------

def change_statuses(cur, overdue_n: int) -> tuple[int, int]:
    cur.execute(
        """
        UPDATE loans SET status = 'overdue', updated_at = now()
        WHERE id IN (SELECT id FROM loans WHERE status = 'active'
                     ORDER BY random() LIMIT %s)
        """,
        (overdue_n,),
    )
    overdue = cur.rowcount

    written_off = 0
    if random.random() < 0.2:       # təxminən hər 5 dövrdən birində
        cur.execute(
            """
            UPDATE loans SET status = 'written_off', updated_at = now()
            WHERE id IN (SELECT id FROM loans WHERE status = 'overdue'
                         ORDER BY random() LIMIT 1)
            """
        )
        written_off = cur.rowcount
    return overdue, written_off


# ---------- bir dövr ----------

def run_once(conn) -> dict:
    # "with conn" bütün dövrü bir tranzaksiya edir:
    # xəta olsa hamısı geri qaytarılır (rollback), olmasa commit olunur.
    with conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM cities")
            city_ids = [row[0] for row in cur.fetchall()]
            if not city_ids:
                raise RuntimeError("cities cədvəli boşdur, əvvəlcə INSERT-ləri işlət")

            stats = {
                "new_customers": new_customers(cur, random.randint(5, 20), city_ids),
                "updated_customers": update_customers(cur, random.randint(1, 5), city_ids),
                "new_loans": new_loans(cur, random.randint(3, 10)),
                "payments": make_payments(cur, random.randint(5, 25)),
            }
            stats["overdue"], stats["written_off"] = change_statuses(cur, random.randint(0, 2))
    return stats


def main():
    parser = argparse.ArgumentParser(description="lending-dwh OLTP simulyatoru")
    parser.add_argument("--runs", type=int, default=int(os.getenv("RUN_COUNT", "1")), help="neçə dövr işləsin")
    args = parser.parse_args()
    conn = connect()
    try:
        for i in range(1, args.runs + 1):
            stats = run_once(conn)
            print(f"[{i}/{args.runs}] {stats}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()