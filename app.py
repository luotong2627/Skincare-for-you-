# ======================================================================
# app.py: the whole Python side of my capstone (Skincare for you!)
# Question the app answers: what products suit my skin type, cheapest first?
#
# MVC , all in one file except the page:
#   MODEL      = build_database() and class SkincareDB (talks to SQLite only;
#                holds all three Milestone 1 questions)
#   CONTROLLER = the routes at the bottom (read the request, ask the model)
#   VIEW       = templates/layout.html (what people see)
#
# Two design patterns from Module II, named where they live:
#   1. FACADE   -> class SkincareDB
#   2. STRATEGY -> by_price / by_name / RULES and the /products route
# ======================================================================
import os
import sqlite3

from flask import Flask, request, redirect, render_template, render_template_string

# --- file locations: BASE is this file's folder, so paths work on any computer
BASE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE, "skincare.db")                     # created automatically
CSV_PATH = os.path.join(BASE, "Capstone_Project_Skincare.csv")  # my data (55 rows)


# ======================================================================
# MODEL, part 1: the database
# ======================================================================
def build_database():
    """Make the table once and fill it from the CSV.
    One row in the table = one product for one skin type."""
    conn = sqlite3.connect(DB_PATH)       # opens skincare.db (creates it if missing)
    conn.execute("""CREATE TABLE IF NOT EXISTS products (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        skin_type TEXT, brand TEXT, name TEXT,
                        product_type TEXT, ingredient TEXT,
                        price REAL, url TEXT)""")
    # fetchone() gives a tuple like (55,), so [0] takes out the number
    count = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    if count == 0:                        # fill only once, never twice
        with open(CSV_PATH) as file:
            lines = file.readlines()
        for line in lines[1:]:            # skip the header line
            parts = line.strip().split(",")   # same loader idea as Milestone 1
            # the ? are placeholders; the values come from the tuple after the SQL
            conn.execute(
                "INSERT INTO products (skin_type, brand, name, product_type,"
                " ingredient, price, url) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (parts[0], parts[1], parts[2], parts[3], parts[4],
                 float(parts[5]), parts[6]))
        conn.commit()                     # save the inserts to the file
    conn.close()


# ======================================================================
# MODEL, part 2: PATTERN 1 = FACADE
# The routes never write SQL. They call these simple methods.
# ======================================================================
class SkincareDB:
    def __init__(self, path=DB_PATH):
        self.path = path
        build_database()                  # make sure the table exists and is filled

    def run(self, sql, values=()):        # the ONE place that talks to SQLite
        conn = sqlite3.connect(self.path)
        rows = conn.execute(sql, values).fetchall()   # a list of tuples
        conn.commit()
        conn.close()
        return rows

    def skin_types(self):                 # for the left menu: oily, dry, ...
        rows = self.run("SELECT DISTINCT skin_type FROM products")
        return [row[0] for row in rows]

    def products_for(self, skin_type):    # the professor's feedback: cheapest first
        return self.run("SELECT name, brand, product_type, ingredient, price, url"
                        " FROM products WHERE skin_type = ? ORDER BY price",
                        (skin_type,))

    def cheapest_type_for(self, skin_type, product_type):   # Milestone 1, question 1
        rows = self.run("SELECT name, brand, ingredient, price, url FROM products"
                        " WHERE skin_type = ? AND product_type = ?"
                        " ORDER BY price LIMIT 1", (skin_type, product_type))
        return rows[0] if rows else None

    # Milestone 1, question 2: which skin types is a product good for?
    def skin_types_for(self, name):
        rows = self.run("SELECT skin_type FROM products WHERE name = ?", (name,))
        return [row[0] for row in rows]

    # Milestone 1, question 3: which products have the ingredient, and for
    # which skin types? Same loop and same .lower() check as my skincare.py,
    # but the rows now come from the SQLite table.
    def ingredient_for_skin_type(self, ingredient):
        products_with_ingredient = []
        seen = []                         # a product repeats once per skin type
        for name, facts in self.run("SELECT name, ingredient FROM products"):
            if ingredient.lower() in facts.lower() and name not in seen:
                seen.append(name)
                products_with_ingredient.append((name, self.skin_types_for(name)))
        return products_with_ingredient


# ======================================================================
# PATTERN 2 = STRATEGY
# A sort "rule" is a small function that is handed over, 
# A product tuple is (name, brand, type, ingredient, price, url).
# ======================================================================
def by_price(product):
    return product[4]


def by_name(product):
    return product[0].lower()


RULES = {"price": by_price, "name": by_name}


# ======================================================================
# CONTROLLER: the routes. Each one reads the request, asks the model,
# and hands the answer to the view (templates/layout.html).
# ======================================================================
app = Flask(__name__, template_folder="template")
db = SkincareDB()                         # the model, made once when the app starts

# the order a routine usually goes in, used to list the numbered steps
ORDER = ["cleanser", "toner", "serum", "treatment", "face oil", "moisturizer", "sunscreen"]


@app.get("/")                             # the welcome page: nothing chosen yet
def home():
    return render_template("layout.html", skin_type=None, sort="price",
                           skin_types=db.skin_types(), products=[], steps=[])


@app.get("/products")                     # e.g. /products?skin_type=dry&sort=name
def show_products():
    skin_type = request.args.get("skin_type", "oily")    # read the request
    sort = request.args.get("sort", "price")
    rule = RULES.get(sort, by_price)                     # STRATEGY: pick the rule
    products = sorted(db.products_for(skin_type), key=rule)   # hand it to sorted()
    # the steps: for each product type this skin type has, the cheapest one
    types = [t for t in ORDER if t in [p[2] for p in products]]
    steps = [(t, db.cheapest_type_for(skin_type, t)) for t in types]
    return render_template("layout.html", skin_type=skin_type, sort=sort,
                           skin_types=db.skin_types(),
                           products=products, steps=steps)


# a plain list of lines, the same idea as the /text view from Live Lab 10
LINES = "{% for line in lines %}<p>{{ line }}</p>{% endfor %}"


@app.get("/skin_types")                   # e.g. /skin_types?name=Milky Oil Cleanser
def show_skin_types():
    name = request.args.get("name", "")
    lines = [f"{name} is listed for: " + ", ".join(db.skin_types_for(name))]
    return render_template_string(LINES, lines=lines)


@app.get("/ingredient")                   # e.g. /ingredient?q=niacinamide
def show_ingredient():
    text = request.args.get("q", "")
    lines = [f"{name}: {', '.join(types)}"
             for name, types in db.ingredient_for_skin_type(text)]
    return render_template_string(LINES, lines=lines or ["No product found."])


if __name__ == "__main__":
    app.run(debug=True, port=5001)        # port 5001 avoids a clash with port 5000