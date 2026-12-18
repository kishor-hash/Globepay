
# 🌍 GlobePay – International Currency Wallet
## 🌐 Live Demo

Try GlobePay here: https://kixhor.pythonanywhere.com/

GlobePay is a Flask-based international wallet demo application that simulates INR to USD currency conversion using virtual wallet balances.

The application demonstrates how a basic international payment workflow operates, including currency conversion, wallet balance management, transaction history, and digital receipts.

**Note:** This is an educational demo project. No real money or actual financial transactions are involved.

## 🚀 Features

- INR to USD currency conversion
- Virtual customer USD wallet
- Virtual merchant INR wallet
- Automatic wallet balance updates
- Transaction history management
- Search transactions by Transaction ID
- Filter transactions by payment status
- Pagination for transaction history
- Digital payment receipt generation
- View previously completed receipts
- Print or save receipts as PDF
- Input validation
- CSRF protection
- Parameterized SQL queries
- Database transaction handling with commit and rollback
- SQLite database persistence

## 🛠️ Technologies Used

- Python
- Flask
- Flask-WTF
- SQLite
- HTML
- CSS
- JavaScript
- Jinja2

## 💱 Currency Conversion

The application uses a fixed demo exchange rate:

**1 USD = 90 INR**

Example:

- INR Amount: ₹900
- USD Amount: $10
- Exchange Rate: ₹90 per USD

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Open the Project Folder

```bash
cd globepay
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate Virtual Environment

Windows:

```bash
.venv\Scripts\activate
```

### 5. Install Required Packages

```bash
pip install Flask Flask-WTF
```

### 6. Run the Application

```bash
python app.py
```

### 7. Open in Browser

```text
http://127.0.0.1:5000
```

## 🗄️ Database

GlobePay uses SQLite to store:

- Customer wallet balance
- Merchant wallet balance
- Transaction ID
- INR amount
- USD amount
- Exchange rate
- Transaction date
- Payment status

Wallet balances and transaction records remain saved after restarting the application.

## 🔐 Security Features

- Input validation to reject invalid amounts
- CSRF token verification using Flask-WTF
- Parameterized SQL queries to reduce SQL injection risk
- Database commit and rollback handling
- Flask debug mode disabled

**Note:** These are basic educational security measures, not a complete production security implementation.

## 📁 Project Structure

```text
globepay/
│
├── app.py
├── globepay.db
├── README.md
│
├── templates/
│   ├── index.html
│   ├── receipt.html
│   └── error.html
│
└── .venv/
```

## 🔮 Future Improvements

- User authentication and login
- Live currency exchange rate API
- Multiple currency support
- Enhanced dashboard and analytics
- Improved production-level security
- Integration with authorised payment providers

## 👨‍💻 Project Purpose

This project was developed to gain practical experience in Python web development, Flask, database management, currency conversion, and basic web application security.

---

**GlobePay – Learn. Build. Transact.**
