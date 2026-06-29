#Python: Extract + Clean 
import csv
def extract(filename):
    with open(filename, 'r') as f:
        return list(csv.DictReader(f))

def clean_customers(rows):
    """
    1. remove exact duplicate rows (same customer_id)
    2. lowercase all emails
    3. title-case all names (Bob Smith not bob smith)
    4. fill missing email with 'unknown@email.com'
    5. fill missing signup_date with '2023-01-01' (placeholder)
    6. return cleaned list
    """
    cleaned = {}
    default_mail = 'unknown@email.com'
    default_date = '2023-01-01'

    for row in rows:
        customer_id = row["customer_id"]

        if customer_id in cleaned:
            continue
        customer = row.copy()

        email = customer.get("email", "")
        if email:
            customer["email"] = email.lower()
        else:
            customer["email"] = default_mail

        customer["name"] = customer["name"].title()

        if not customer.get("signup_date"):
            customer["signup_date"] = default_date

        cleaned[customer_id] = customer

    return list(cleaned.values())

def clean_orders(rows):
    """
    1. fill missing amount with 0
    2. convert amount to float
    3. return cleaned list
    """
    cleaned = {}
    default_amount = 0.0

    for row in rows:
        order_id = row["order_id"]

        if order_id in cleaned:
            continue

        order = row.copy()

        amount = order.get("amount")
        if amount:
            order["amount"] = float(amount)
        else:
            order["amount"] = default_amount

        cleaned[order_id] = order

    return list(cleaned.values())

#Python: Validate 
def validate(customers, orders):
    """
    1. find orphan orders - orders whose customer_id doesn't exist in customers
       print a warning listing them
    2. find customers with no orders at all
       print them as informational (not an error)
    3. return the list of valid order rows only (drop orphans before loading)
    """
    valid_id = {customer["customer_id"] for customer in customers}
    valid_orders = []
    ordered_customer_id = set()

    for order in orders:
        if order["customer_id"] in valid_id:
            valid_orders.append(order)
            ordered_customer_id.add(order["customer_id"])
        else:
            print(f"Orphan order found: {order}.")

    for customer in customers:
        if customer["customer_id"] not in ordered_customer_id:
            print(f"{customer['name']} with id {customer['customer_id']} has no order yet.")
    return valid_orders

#Python: Load
import psycopg2 

def load_customers(customers, conn):
    cursor = conn.cursor()
    for c in customers:
        cursor.execute("""
            INSERT INTO customers (customer_id, name, email, signup_date, country)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (customer_id) DO NOTHING
        """, (c['customer_id'], c['name'], c['email'], c['signup_date'], c['country']))
    conn.commit()
    cursor.close()

def load_orders(orders, conn):
    cursor = conn.cursor()
    for o in orders:
        cursor.execute("""
            INSERT INTO orders (order_id, customer_id, amount, order_date)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (order_id) DO NOTHING
        """, (o['order_id'], o['customer_id'], o['amount'], o['order_date']))
    conn.commit()
    cursor.close()

    

#Run it all together and print a summary
def run_pipeline():
    conn = psycopg2.connect(host="localhost", database="customers_db",
                              user="postgres", password="Hamararchy_1")
    
    print("📥 Extracting...")
    raw_customers = extract('/Users/Marydoris/Cleotha/Multi-Source Customer Data Pipeline/customers.csv')
    raw_orders = extract('/Users/Marydoris/Cleotha/Multi-Source Customer Data Pipeline/orders.csv')
    
    print("🔧 Cleaning...")
    customers = clean_customers(raw_customers)
    orders = clean_orders(raw_orders)
    
    print("✅ Validating...")
    valid_orders = validate(customers, orders)
    
    print("⬆️  Loading...")
    load_customers(customers, conn)
    load_orders(valid_orders, conn)
    
    print("🎉 Pipeline complete!")
    conn.close()

run_pipeline()