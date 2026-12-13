# Skincare for you! (INFO 5001 Capstone, Milestone 2)

A Flask + SQLite webapp. Choose a skin type and see Sephora Canada skincare products for it, cheapest first, plus the cheapest pick for each step of a routine (cleanser, toner, serum, moisturizer, sunscreen).

## How to run
**Option A (no install): open the live site** at https://codingstuff.pythonanywhere.com

**Option B: run it on your own computer**
1. Get the code: `git clone https://github.com/luotong2627/Skincare-for-you-.git`, then `cd Skincare-for-you-`
2. Install Flask: `pip install flask`
3. Start the app: `python app.py`
4. Open http://127.0.0.1:5001 in a browser.

## How to click through it
1. The first page is the welcome page. Pick a skin type in the left menu (Oily, Combination, Dry, Normal, Sensitive).
2. The page shows the cheapest pick for each step, then every product for that skin type, cheapest first.
3. Click **Price** or **Name** at the top right of the panel to re-sort the products.
4. Click any product card to see it on Sephora Canada.
5. Try the two links under "More questions" in the left menu:
   - Products with niacinamide: http://127.0.0.1:5001/ingredient?q=niacinamide (change the word after `q=` to search any ingredient)
   - Skin types for a product: http://127.0.0.1:5001/skin_types?name=Milky%20Oil%20Cleanser (change the name after `name=` to look up any product)

## Files
- `app.py`: all the Python (the database, my Milestone 1 functions, and the routes).
- `template/layout.html`: the page people see.
- `Capstone_Project_Skincare.csv`: the data (30 products, 55 rows, one row per product per skin type). On first start it is loaded into `skincare.db` (SQLite), which the app creates by itself.

## Design patterns (named in comments in app.py)
1. **Facade**: class `SkincareDB`. The routes never write SQL; they call its methods.
2. **Strategy**: `by_price` and `by_name` sort rules, picked in the `/products` route and handed to `sorted()`.

## Deployment
The app is deployed on PythonAnywhere: https://codingstuff.pythonanywhere.com

The two extra routes also work on the live site:
- https://codingstuff.pythonanywhere.com/ingredient?q=niacinamide
- https://codingstuff.pythonanywhere.com/skin_types?name=Milky%20Oil%20Cleanser

The code is also on GitHub: https://github.com/luotong2627/Skincare-for-you-
