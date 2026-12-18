
from flask import Flask, render_template, request
from flask_wtf.csrf import CSRFProtect
from datetime import datetime
import uuid
import sqlite3
import math
import os

app = Flask(__name__)

# CSRF Security Setup
app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY",
    "globepay-demo-secret-key-change-before-deployment"
)

csrf = CSRFProtect(app)


# STEP 1: Initialize Database
def init_db():

    conn = sqlite3.connect("globepay.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            transaction_id TEXT PRIMARY KEY,
            inr_amount REAL NOT NULL,
            usd_amount REAL NOT NULL,
            exchange_rate REAL NOT NULL,
            date TEXT NOT NULL,
            status TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS wallets (
            id INTEGER PRIMARY KEY,
            customer_balance REAL NOT NULL,
            merchant_balance REAL NOT NULL
        )
    """)

    cursor.execute("""
        INSERT OR IGNORE INTO wallets
        (id, customer_balance, merchant_balance)
        VALUES (1, 10000.00, 0.00)
    """)

    conn.commit()
    conn.close()


init_db()


# STEP 2: Load Wallet Balances
conn = sqlite3.connect("globepay.db")
cursor = conn.cursor()

cursor.execute("""
    SELECT customer_balance, merchant_balance
    FROM wallets
    WHERE id = 1
""")

wallet_data = cursor.fetchone()
print("DATABASE LOCATION:", os.path.abspath("globepay.db"))
print("DATABASE WALLET DATA:", wallet_data)

wallet_balance = wallet_data[0]
merchant_balance = wallet_data[1]
print("APP CUSTOMER BALANCE:", wallet_balance)
print("APP MERCHANT BALANCE:", merchant_balance)

conn.close()


# STEP 3: Home Page
@app.route("/")
def home():

    search_query = request.args.get("search", "").strip()
    status_filter = request.args.get("status", "all")

    page = request.args.get("page", 1, type=int)
    per_page = 5

    conn = sqlite3.connect("globepay.db")
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    conditions = []
    params = []

    if search_query:
        conditions.append("transaction_id LIKE ?")
        params.append("%" + search_query + "%")

    if status_filter == "successful":
        conditions.append("status = ?")
        params.append("Successful")

    elif status_filter == "failed":
        conditions.append("status = ?")
        params.append("Failed")

    where_clause = ""

    if conditions:
        where_clause = "WHERE " + " AND ".join(conditions)

    # Count Filtered Transactions
    cursor.execute(
        f"SELECT COUNT(*) FROM transactions {where_clause}",
        params
    )

    total_transactions = cursor.fetchone()[0]

    # Calculate Total Pages
    total_pages = max(
        1,
        (total_transactions + per_page - 1) // per_page
    )

    page = max(1, min(page, total_pages))
    offset = (page - 1) * per_page

    # Fetch Filtered Transactions
    cursor.execute(
        f"""
        SELECT * FROM transactions
        {where_clause}
        ORDER BY rowid DESC
        LIMIT ? OFFSET ?
        """,
        params + [per_page, offset]
    )

    transactions = cursor.fetchall()
    conn.close()

    return render_template(
        "index.html",
        balance=wallet_balance,
        merchant_balance=merchant_balance,
        transactions=transactions,
        page=page,
        total_pages=total_pages,
        search_query=search_query,
        status_filter=status_filter
    )


# STEP 4: Convert INR to USD
@app.route("/convert", methods=["POST"])
def convert():

    global wallet_balance, merchant_balance

    # Input Validation
    amount = request.form.get("inr_amount", "").strip()

    if not amount:
        return render_template(
            "error.html",
            error_title="Invalid Amount",
            error_message="Please enter an amount."
        )

    try:
        inr_amount = float(amount)

        if not math.isfinite(inr_amount):
            raise ValueError

    except ValueError:
        return render_template(
            "error.html",
            error_title="Invalid Amount",
            error_message="Please enter a valid amount."
        )

    if inr_amount <= 0:
        return render_template(
            "error.html",
            error_title="Invalid Amount",
            error_message="Amount must be greater than zero."
        )

    # Currency Conversion
    exchange_rate = 90
    usd_amount = inr_amount / exchange_rate

    # Wallet Balance Check
    if usd_amount > wallet_balance:

        transaction = {
            "transaction_id": "GP" + uuid.uuid4().hex[:8].upper(),
            "inr_amount": inr_amount,
            "usd_amount": usd_amount,
            "exchange_rate": exchange_rate,
            "date": datetime.now().strftime("%d-%m-%Y %I:%M %p"),
            "status": "Failed"
        }

        # Save Failed Transaction
        conn = sqlite3.connect("globepay.db")

        try:
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO transactions
                (transaction_id, inr_amount, usd_amount,
                 exchange_rate, date, status)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                transaction["transaction_id"],
                transaction["inr_amount"],
                transaction["usd_amount"],
                transaction["exchange_rate"],
                transaction["date"],
                transaction["status"]
            ))

            conn.commit()

        except sqlite3.Error:
            conn.rollback()

            return render_template(
                "error.html",
                error_title="Payment Failed",
                error_message="Unable to save transaction. Please try again."
            )

        finally:
            conn.close()

        return render_template(
            "error.html",
            error_title="Insufficient Balance",
            error_message="Your wallet does not have enough balance for this payment."
        )

    # Calculate New Wallet Balances
    new_wallet_balance = wallet_balance - usd_amount
    new_merchant_balance = merchant_balance + inr_amount

    # Create Successful Transaction
    transaction = {
        "transaction_id": "GP" + uuid.uuid4().hex[:8].upper(),
        "inr_amount": inr_amount,
        "usd_amount": usd_amount,
        "exchange_rate": exchange_rate,
        "date": datetime.now().strftime("%d-%m-%Y %I:%M %p"),
        "status": "Successful"
    }

    # STEP 5: Database Transaction Safety
    conn = sqlite3.connect("globepay.db")

    try:
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE wallets
            SET customer_balance = ?, merchant_balance = ?
            WHERE id = 1
        """, (new_wallet_balance, new_merchant_balance))

        cursor.execute("""
            INSERT INTO transactions
            (transaction_id, inr_amount, usd_amount,
             exchange_rate, date, status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            transaction["transaction_id"],
            transaction["inr_amount"],
            transaction["usd_amount"],
            transaction["exchange_rate"],
            transaction["date"],
            transaction["status"]
        ))

        conn.commit()

    except sqlite3.Error:
        conn.rollback()

        return render_template(
            "error.html",
            error_title="Payment Failed",
            error_message="Unable to complete payment. Please try again."
        )

    finally:
        conn.close()

    # Update Python Wallet Balances
    wallet_balance = new_wallet_balance
    merchant_balance = new_merchant_balance

    return render_template(
        "receipt.html",
        transaction=transaction
    )


# STEP 6: View Old Receipt
@app.route("/receipt/<transaction_id>")
def view_receipt(transaction_id):

    conn = sqlite3.connect("globepay.db")
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM transactions
        WHERE transaction_id = ?
    """, (transaction_id,))

    transaction = cursor.fetchone()
    conn.close()

    if transaction is None:
        return "<h2>Receipt not found!</h2><a href='/'>Back</a>", 404

    return render_template(
        "receipt.html",
        transaction=transaction
    )


# STEP 7: Run Application
if __name__ == "__main__":
    app.run(debug=False)
