from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import json
import os
import urllib.request
from datetime import datetime
import firebase_admin
from firebase_admin import credentials
from firebase_admin import db

app = Flask(__name__, template_folder="templates")
app.secret_key = "aroghiya_secret_2024"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PRODUCTS_FILE = os.path.join(BASE_DIR, "products.json")
BILLS_FILE = os.path.join(BASE_DIR, "bills.json")
SERVICE_ACCOUNT_FILE = os.path.join(BASE_DIR, "serviceAccountKey.json")
FIREBASE_API_KEY = "AIzaSyCsloM4Rku0_P0OsOfQbP_PmhBnuYPFJhU"

# Initialize Firebase Admin SDK
try:
    if not firebase_admin._apps:
        cred = credentials.Certificate(SERVICE_ACCOUNT_FILE)
        firebase_admin.initialize_app(cred, {
            'databaseURL': 'https://aroghiyaullagam-e78eb-default-rtdb.firebaseio.com'
        })
    FIREBASE_ENABLED = True
    print("Firebase Admin SDK initialized successfully!")
except firebase_admin.exceptions.AlreadyExistsError:
    FIREBASE_ENABLED = True
    print("Firebase app already initialized")
except Exception as e:
    print(f"Firebase initialization error: {e}")
    FIREBASE_ENABLED = False

def load_json(filepath):
    if not os.path.exists(filepath):
        return []
    with open(filepath, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except (json.JSONDecodeError, UnicodeDecodeError):
            return []

def save_json(filepath, data):
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def verify_firebase_id_token(id_token):
    url = f"https://identitytoolkit.googleapis.com/v1/accounts:lookup?key={FIREBASE_API_KEY}"
    payload = json.dumps({"idToken": id_token}).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            result = json.load(resp)
            users = result.get("users", [])
            if not users:
                return None
            return users[0]
    except Exception:
        return None

# ---------- Auth ----------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        if username == "admin" and password == "admin123":
            session["user"] = username
            return redirect(url_for("billing"))
        return render_template("login.html", error="Invalid credentials")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/firebase_login", methods=["POST"])
def firebase_login():
    data = request.get_json(silent=True) or {}
    id_token = data.get("idToken")
    if not id_token:
        return jsonify({"error": "Missing Firebase ID token"}), 400

    user = verify_firebase_id_token(id_token)
    if not user:
        return jsonify({"error": "Invalid Firebase token"}), 401

    session["user"] = user.get("email") or user.get("localId")
    session["firebase_uid"] = user.get("localId")
    return jsonify({"success": True, "user": session["user"]})

# ---------- Billing ----------
@app.route("/billing")
def billing():
    if "user" not in session:
        return redirect(url_for("login"))
    products = load_json(PRODUCTS_FILE)
    return render_template("billing.html", products=products)

@app.route("/save_bill", methods=["POST"])
def save_bill():
    if "user" not in session:
        return jsonify({"error": "Unauthorized"}), 401
    try:
        data = request.get_json()
        bills = load_json(BILLS_FILE)
        bill_id = f"BILL{len(bills)+1:04d}"
        user_name = data.get("user") or data.get("customer") or "Walk-in"
        bill = {
            "id": bill_id,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "user": user_name,
            "customer": user_name,
            "customer_number": data.get("customer_number", ""),
            "bill_creator": data.get("bill_creator", ""),
            "items": data.get("items", []),
            "subtotal": data.get("subtotal", 0),
            "discount": data.get("discount", 0),
            "tax": data.get("tax", 0),
            "total": data.get("total", 0),
            "payment_mode": data.get("payment_mode", "Cash"),
        }
        bills.append(bill)
        save_json(BILLS_FILE, bills)
        
        # Save to Firebase Realtime Database
        if FIREBASE_ENABLED:
            try:
                ref = db.reference(f'bills/{bill_id}')
                ref.set(bill)
                print(f"Bill {bill_id} saved to Firebase")
            except Exception as fb_error:
                print(f"Firebase write error: {fb_error}")
        
        return jsonify({"success": True, "bill_id": bill_id})
    except Exception as e:
        print(f"Error saving bill: {e}")
        return jsonify({"error": str(e)}), 500

# ---------- Products ----------
@app.route("/add_product", methods=["GET", "POST"])
def add_product():
    if "user" not in session:
        return redirect(url_for("login"))
    products = load_json(PRODUCTS_FILE)
    if request.method == "POST":
        try:
            action = request.form.get("action")
            if action == "add":
                product = {
                    "id": f"P{len(products)+1:04d}",
                    "name": request.form.get("name"),
                    "category": request.form.get("category"),
                    "price": float(request.form.get("price", 0)),
                    "unit": request.form.get("unit"),
                    "stock": int(request.form.get("stock", 0)),
                }
                products.append(product)
                save_json(PRODUCTS_FILE, products)
                
                # Save to Firebase
                if FIREBASE_ENABLED:
                    try:
                        ref = db.reference(f'products/{product["id"]}')
                        ref.set(product)
                        print(f"Product {product['id']} saved to Firebase")
                    except Exception as fb_error:
                        print(f"Firebase write error: {fb_error}")
            
            elif action == "delete":
                pid = request.form.get("product_id")
                products = [p for p in products if p["id"] != pid]
                save_json(PRODUCTS_FILE, products)
                
                # Delete from Firebase
                if FIREBASE_ENABLED:
                    try:
                        ref = db.reference(f'products/{pid}')
                        ref.delete()
                        print(f"Product {pid} deleted from Firebase")
                    except Exception as fb_error:
                        print(f"Firebase delete error: {fb_error}")
            
            elif action == "edit":
                pid = request.form.get("product_id")
                for p in products:
                    if p["id"] == pid:
                        p["name"] = request.form.get("name")
                        p["category"] = request.form.get("category")
                        p["price"] = float(request.form.get("price", 0))
                        p["unit"] = request.form.get("unit")
                        p["stock"] = int(request.form.get("stock", 0))
                save_json(PRODUCTS_FILE, products)
                
                # Update in Firebase
                if FIREBASE_ENABLED:
                    try:
                        ref = db.reference(f'products/{pid}')
                        ref.set(p)
                        print(f"Product {pid} updated in Firebase")
                    except Exception as fb_error:
                        print(f"Firebase update error: {fb_error}")
            
            return redirect(url_for("add_product"))
        except Exception as e:
            print(f"Error in add_product: {e}")
            return render_template("add_product.html", products=products, error=str(e))
    
    return render_template("add_product.html", products=products)

@app.route("/api/products")
def api_products():
    return jsonify(load_json(PRODUCTS_FILE))

# ---------- Bill History ----------
@app.route("/bill_history")
def bill_history():
    if "user" not in session:
        return redirect(url_for("login"))
    bills = load_json(BILLS_FILE)
    bills.sort(key=lambda x: x["date"], reverse=True)
    return render_template("bill_history.html", bills=bills)

@app.route("/bill_print/<bill_id>")
def bill_print(bill_id):
    if "user" not in session:
        return redirect(url_for("login"))
    bills = load_json(BILLS_FILE)
    bill = next((b for b in bills if b["id"] == bill_id), None)
    if not bill:
        return "Bill not found", 404
    return render_template("bill_print.html", bill=bill)

@app.route("/delete_bill/<bill_id>", methods=["POST"])
def delete_bill(bill_id):
    if "user" not in session:
        return redirect(url_for("login"))
    bills = load_json(BILLS_FILE)
    bills = [b for b in bills if b["id"] != bill_id]
    save_json(BILLS_FILE, bills)
    return redirect(url_for("bill_history"))

if __name__ == "__main__":
    if not os.path.exists(PRODUCTS_FILE) or not load_json(PRODUCTS_FILE):
        save_json(PRODUCTS_FILE, [
            {"id": "P0001", "name": "தேங்காய் எண்ணெய்", "category": "Oils", "price": 185.00, "unit": "litre", "stock": 30, "image": "/static/images/coconut_oil.jpg"},
            {"id": "P0002", "name": "எள்ளு எண்ணெய்", "category": "Oils", "price": 220.00, "unit": "litre", "stock": 25, "image": "/static/images/sesame_oil.jpg"},
            {"id": "P0003", "name": "கடலை எண்ணெய்", "category": "Oils", "price": 210.00, "unit": "litre", "stock": 20, "image": "/static/images/groundnut_oil.avif"},
            {"id": "P0004", "name": "சூரியகாந்தி எண்ணெய்", "category": "Oils", "price": 190.00, "unit": "litre", "stock": 18, "image": "/static/images/sunflower_oil.jfif"},
            {"id": "P0005", "name": "கடுகு எண்ணெய்", "category": "Oils", "price": 200.00, "unit": "litre", "stock": 15, "image": "/static/images/mustard_oil.webp"},
            {"id": "P0006", "name": "நிலச்சீறு எண்ணெய்", "category": "Oils", "price": 175.00, "unit": "litre", "stock": 22, "image": "/static/images/nilachiru_oil.jfif"},
        ])
    if not os.path.exists(BILLS_FILE):
        save_json(BILLS_FILE, [])
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
