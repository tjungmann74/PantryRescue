import types

from google import genai
from google.genai import errors, types
from datetime import datetime, timedelta 
import os

from dotenv import dotenv_values, load_dotenv

from cs50 import SQL
from flask import Flask, flash, json, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

from helpers import apology, login_required

# Configure application
app = Flask(__name__)

# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configure CS50 Library to use SQLite database
db = SQL("sqlite:///d.db")

# API KEY
load_dotenv(override=True)
api_key = os.getenv("GEMINI_API_KEY")

# Inicialization of AI client
client = genai.Client(
    api_key=api_key,
    http_options=types.HttpOptions(
        timeout=30000, # 30s 
        retry_options=types.HttpRetryOptions(attempts=2),
    )
)

@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response

@app.route("/", methods=["GET", "POST"])
@login_required
def index():
    """Show fridge and add items"""
    if request.method == "POST":
        # Handeling when adding items
        item_id = request.form.get("item_id")
        quantity = request.form.get("quantity")
        unit = request.form.get("unit")
        expiration_date = request.form.get("expiration_date")

        # Basic validation check for missing values
        if not item_id:
            return apology("Must select an item", 400)
        if not quantity:
            return apology("Must provide quantity", 400)
        if not unit:
            return apology("Must provide unit", 400)
        if not expiration_date:
            return apology("Must provide expiration date", 400)

        # Verify item exists in the initial items list
        rows = db.execute(
            """
            SELECT 
                items.id, 
                items.name  
            FROM items
            WHERE items.id = ?  
            """,
            item_id, #session["user_id"] > AND item_specs.user_id = ?
        )
        if len(rows) != 1:
            return apology("Item does not exist in the items list", 400)

        # Validate quantity is a positive whole integer
        try:
            consumed_qty = int(quantity)
        except ValueError:
            return apology("Quantity must be a valid whole number", 400)

        if consumed_qty <= 0:
            return apology("Quantity must be greater than zero", 400)

        # Allowed units matching options
        VALID_UNITS = [
            "grams (g)",
            "kilograms (kg)",
            "milliliters (ml)",
            "liters (l)",
            "pieces (pcs)"
        ]

        if unit not in VALID_UNITS:
            return apology("Invalid unit selected", 400)
        
        # Validate expiration date format (must be YYYY-MM-DD)
        try:
            datetime.strptime(expiration_date, "%Y-%m-%d")
        except ValueError:
            return apology("Invalid date format (must be YYYY-MM-DD)", 400)
        
        ##########
        # Insert item into user's fridge (item_specs)
        db.execute(
            """
            INSERT INTO item_specs (user_id, item_id, quantity, unit, expiration_date)
            VALUES (?, ?, ?, ?, ?)
            """,
            session["user_id"], item_id, quantity, unit, expiration_date
        )

        return redirect("/fridge")

    else:
        items = db.execute("SELECT id, name FROM items ORDER BY name ASC")
        return render_template("index.html", items=items)

@app.route("/fridge", methods=["GET", "POST"])
@login_required
def fridge():
    """Show items in the fridge"""
    fridge_items = db.execute("""
        SELECT 
            item_specs.id AS spec_id,
            items.name,
            item_specs.quantity,
            item_specs.unit,
            item_specs.expiration_date
        FROM item_specs
        JOIN items ON item_specs.item_id = items.id
        WHERE item_specs.user_id = ?
        ORDER BY item_specs.expiration_date ASC
    """, session["user_id"])

    return render_template("fridge.html", fridge_items=fridge_items)
    
@app.route("/consume", methods=["GET", "POST"])
@login_required  
def consume():  

    if request.method =="POST":
        #print("DEBUG FORM:", request.form)
        # getting values
        item = request.form.get("item")
        num_consumed = request.form.get("numconsumed")
        unit = request.form.get("unit")
        expiration_date = request.form.get("expiration_date")

        # Check for missing values
        if not item:
            return apology("Must select an item", 400)
        if not num_consumed:
            return apology("Must provide quantity", 400)
        if not unit:
            return apology("Must provide unit", 400)
        if not expiration_date:
            return apology("Must provide expiration date", 400)

        # Verify item existence and ownership in the database
        rows = db.execute(
            """
            SELECT id, quantity, unit, expiration_date 
            FROM item_specs 
            WHERE id = ? AND user_id = ?
            """,
            item, session["user_id"]
        )
        if len(rows) != 1:
            return apology("Item does not exist in your fridge", 400)

        # Extracting info about an item from rows where the query lies
        stored_item = rows[0]
        db_qty = stored_item["quantity"]
        db_unit = stored_item["unit"]
        db_exp_date = stored_item["expiration_date"]

        # Validate quantity is a positive whole integer
        try:
            consumed_qty = int(num_consumed)
        except ValueError:
            return apology("Quantity must be a valid whole number", 400)

        if consumed_qty <= 0:
            return apology("Quantity must be greater than zero", 400)

        if consumed_qty > db_qty:
            return apology(f"Cannot consume more than available ({db_qty} {db_unit})", 400)

        # Validate expiration date format (must be YYYY-MM-DD)
        try:
            datetime.strptime(expiration_date, "%Y-%m-%d")
        except ValueError:
            return apology("Invalid date format (must be YYYY-MM-DD)", 400)

        # Verify expiration date matches database record
        if expiration_date != db_exp_date:
            return apology("Expiration date mismatch", 400)

        # Verify unit matches database record
        if unit != db_unit:
            return apology("Unit mismatch", 400)

        # Update database (delete if empty, otherwise decrease quantity)
        remaining_qty = db_qty - consumed_qty

        if remaining_qty == 0:
            db.execute("DELETE FROM item_specs WHERE id = ? AND user_id = ?", item, session["user_id"])
        else:
            db.execute(
                "UPDATE item_specs SET quantity = ? WHERE id = ? AND user_id = ?",
                remaining_qty, item, session["user_id"]
            )

        return redirect("/fridge")
    
    else:
        fridge_items = db.execute("""
                    SELECT 
                        item_specs.id AS id,
                        items.name AS name,
                        item_specs.unit AS unit,
                        item_specs.expiration_date AS expiration_date
                    FROM item_specs
                    JOIN items ON item_specs.item_id = items.id
                    WHERE item_specs.user_id = ?
                    ORDER BY item_specs.expiration_date ASC
                """, session["user_id"])
        return render_template("consume.html", fridge_items=fridge_items)

@app.route("/recipie", methods=["GET", "POST"])
@login_required
def recipie(): 
    if request.method == "POST":
        currDate = datetime.today()
        endDate = currDate + timedelta(days=3)

        currDate = currDate.strftime('%Y-%m-%d')
        endDate = endDate.strftime('%Y-%m-%d')
        ## ALL items that arent expired == fresh
        fridge_items = db.execute("""
                            SELECT 
                                item_specs.id AS id,
                                items.name AS name,
                                item_specs.quantity AS quantity,
                                item_specs.unit AS unit,
                                item_specs.expiration_date AS expiration_date
                            FROM item_specs
                            JOIN items ON item_specs.item_id = items.id
                            WHERE item_specs.user_id = ? AND expiration_date >= ?
                            ORDER BY item_specs.expiration_date ASC
                        """, session["user_id"], currDate)
        # there are no items in fridge/query return 0 rows
        if len(fridge_items) == 0:
                    return apology("Your fridge is empty, cant generate recipe", 400)
        
        # between expired and fresh == orange
        expiring_soon = db.execute("""
                            SELECT 
                                item_specs.id AS id,
                                items.name AS name,
                                item_specs.quantity AS quantity,
                                item_specs.unit AS unit,
                                item_specs.expiration_date AS expiration_date
                            FROM item_specs
                            JOIN items ON item_specs.item_id = items.id
                            WHERE item_specs.user_id = ? AND expiration_date BETWEEN ? AND ?
                            ORDER BY item_specs.expiration_date ASC
                        """, session["user_id"], currDate, endDate)
        # agreed foramt for api query
        all_ingredients = "\n".join(
                    f"- {row['name']}: {row['quantity']} {row['unit']} (expires {row['expiration_date']})"
                    for row in fridge_items
                )
        priority_ingredients = "\n".join(
            f"- {row['name']}: {row['quantity']} {row['unit']} (expires {row['expiration_date']})"
            for row in expiring_soon
        )

       
        ## Simple check and fall back control (adapted from suggets fromat from AI constructed from my idea)
        recipe = None # If every model fails, there is no recipe

        models = [
            "gemini-3.5-flash",
            "gemini-3.5-flash-light",
            "gemini-2.5-flash"
        ]

        ingredient_content = f"""
                                priority_ingredients:
                                {priority_ingredients}
                    
                                all_ingredients:
                                {all_ingredients}
                                """
        # System prompt generated by AI from my set of instructions. So its well written and behaves accurately
        sys_instruct_prompt = """
                                You are a practical home chef assistant. Create one realistic, easy-to-follow recipe based on the user's fridge inventory.
                    
                                You will receive two lists in the input:
                                1. "priority_ingredients": Ingredients expiring soonest that the recipe should be built around.
                                2. "all_ingredients": The full list of available ingredients in the fridge, provided so you can optionally combine them with the priority ingredients.
                    
                                Rules:
                                1. Base the recipe on "priority_ingredients", using as many of them as naturally taste good together. If "priority_ingredients" is empty, do not force the recipe around priority items—choose freely from "all_ingredients" instead.
                                2. Use ONLY ingredients from "priority_ingredients" and "all_ingredients", and do not exceed the available quantities listed. You may assume basic pantry staples (water, salt, black pepper, cooking oil) are available, but do not add extra main ingredients the user does not have.
                                3. Only combine ingredients that actually work well together—you do not need to use every item in the fridge.
                                4. Respond ONLY with a valid JSON object. Do not include markdown formatting, backticks, or extra text outside the JSON.
                    
                                Return the recipe using this exact JSON schema:
                                {
                                    "title": "Creamy Chicken Pasta",
                                    "ingredients": [
                                        "500g Chicken",
                                        "200g Pasta",
                                        "2 Tomatoes"
                                    ],
                                    "instructions": [
                                        "Boil the pasta in salted water until al dente.",
                                        "Season and cook the chicken in a pan over medium heat until golden.",
                                        "Add chopped tomatoes and toss everything together before serving."
                                    ],
                                    "prep_time": 25,
                                    "servings": 2
                                }
                    
                                Field rules:
                                - "title": string
                                - "ingredients": list of strings (with quantities and units)
                                - "instructions": list of strings (step-by-step cooking directions)
                                - "prep_time": integer (total time in minutes)
                                - "servings": integer (number of portions)
                                """
        # the check it self is fine tuned by Ai. the api is originaly from ai lecture but openAi is paid so i reasearched free gemini version
        # https://aistudio.google.com/docs/get-started
        for model in models:
            try:
                response = client.models.generate_content(
                            model=model,
                            contents= ingredient_content,
                            config = 
                            {
                                "system_instruction": sys_instruct_prompt,
                                "response_mime_type": "application/json"
                            }
                )
                
                recipe = json.loads(response.text) # PASS the recipe
                break
            except errors.APIError as e:
                print(f"{model} failed: {e.code}")

                if e.code not in (429, 500, 502, 503, 504):
                    break

            except (json.JSONDecodeError, TypeError, ValueError) as e:
                print(f"Invalid recipe response from {model}: {e}")

        if recipe is None:
            return apology("Unable to generate recipe", 503)

        return render_template("recipie.html", recipe=recipe)
    
    elif request.method == "GET":
        return render_template("recipie.html", recipe=None)


@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""

    # Forget any user_id
    session.clear()

    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":
        # Ensure username was submitted
        if not request.form.get("username"):
            return apology("must provide username", 403)

        # Ensure password was submitted
        elif not request.form.get("password"):
            return apology("must provide password", 403)

        # Query database for username
        rows = db.execute(
            "SELECT * FROM users WHERE username = ?", request.form.get("username")
        )

        # Ensure username exists and password is correct
        if len(rows) != 1 or not check_password_hash(
            rows[0]["hash"], request.form.get("password")
        ):
            return apology("invalid username and/or password", 403)

        # Remember which user has logged in
        session["user_id"] = rows[0]["id"]

        # Redirect user to home page
        return redirect("/")

    # User reached route via GET (as by clicking a link or via redirect)
    else:
        return render_template("login.html")


@app.route("/logout")
def logout():
    """Log user out"""

    # Forget any user_id
    session.clear()

    # Redirect user to login form
    return redirect("/")

@app.route("/register", methods=["GET", "POST"])
def register():
    """Register user"""
    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":
        # Ensure username was submitted
        if not request.form.get("username"):
            return apology("must provide username", 400)

        # Ensure password was submitted
        elif not request.form.get("password"):
            return apology("must provide password", 400)

        # Confirm passwd
        elif not request.form.get("confirmation"):
                        return apology("must confirm password", 400)
        # Confirm passwd
        elif not (request.form.get("confirmation") == request.form.get("password")):
                        return apology("password must match confirmation", 400)

        # Query database for username
        passwd = request.form.get("password")
        hash = generate_password_hash(passwd, method='scrypt', salt_length=16)
        try:
            db.execute(
                "INSERT into users (username, hash) VALUES(?, ?)", request.form.get("username"), hash
            )
        except ValueError:
            return apology("this username already exusts", 400)
            #return redirect("/register")

        # Redirect user to login page after registering
        return redirect("/login")

    # User reached route via GET (as by clicking a link or via redirect)
    else:
        return render_template("register.html")

