# E-Commerce Management System

## Project Overview

The E-Commerce Management System is a web-based application developed using Python Flask and MySQL. It allows customers to browse products, manage shopping carts, place orders and track their purchases. Administrators can manage products and monitor customer orders.

## Technologies Used

- Python
- Flask
- MySQL
- HTML
- CSS
- JavaScript
- MySQL Connector
- Werkzeug

## Main Features

### Customer Module
- Customer registration and login
- Browse and search products
- Add products to cart
- Increase or decrease product quantities
- Remove products from cart
- Checkout with simulated payment options
- View order history and order details
- Manage account and profile
- Change password
- Delete account

### Admin Module
- Admin login
- Manage products
- Add, edit and delete products
- View customer orders
- Update order status

## Database

The application uses MySQL.

Database name: `ecommerce_db`

Main tables:
- admins
- customers
- categories
- products
- carts
- cart_items
- orders
- order_items
- payments

A database backup is included as `ecommerce_db_backup.sql`.

## Project Structure

```text
Ecommerce_Project/
│
├── static/
├── templates/
├── database/
├── database_setup/
├── app.py
├── db.py
├── create_admin.py
├── requirements.txt
├── ecommerce_db_backup.sql
├── .gitignore
└── README.md
```

## Installation and Setup

1. Install Python and MySQL.
2. Clone or download this repository.
3. Open the project folder in a terminal.
4. Create and activate a virtual environment.

Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

5. Install the required packages.

```bash
pip install -r requirements.txt
```

6. Create the MySQL database and import the supplied SQL backup using MySQL Workbench.
7. Configure the database connection and application secret key in your local `.env` file, following the variable names used in `db.py` and `app.py`.
8. Run the application.

```bash
python app.py
```

9. Open the following address in your browser:

```text
http://127.0.0.1:5000/
```

## Important Notes

- The `.env` file contains private configuration and should not be uploaded to GitHub.
- The `venv` folder is excluded from the repository.
- Payment options are simulated for project demonstration purposes. No real payments are processed.

## Project Purpose

This project demonstrates the practical application of Python Flask, MySQL database management, CRUD operations, user authentication, session handling and web development.
