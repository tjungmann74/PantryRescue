# NAME: PANTRY RESCUE
#### Video Demo:  <URL HERE> https://youtu.be/kR0j1c_95qo
#### Description:
Pantry rescue is web based app which helps to generate recipe based on food that has user in his fridge using AI API. The so called optimization is that it must ustilize the food that is going to expired in 3 days. It does not take into the account expired food and for context and qualitz of the redipe it uses all ( and fresh) items in the fridge. Also the prompt  expects that zou have basic ingredients like salt, peper, water and spices at your disposal. Meaning there is "standardized" list of items that can be added to the usres fridge. It can be used by almost anyone to keep track what food they have and their expiration date with the opertunity to use for quick recipes utilizing exactly the food they have.

Built with a lightweight Flask backend and an SQLite database, the application leverages the Gemini API to deliver fast, AI-powered functionality. 

registration/login → adding food → tracking expiration → consuming items → generating a recipe
After succesfull registration user can log in and right away he can add his fod to the fridge. After consuming the item he can delete iyt frrom the virtual fridge or just keep track of the items he has. For quick recipe he can use geretaing general recipe feature that is tailored to use food items he has.

### Installation instructions:

#### APP.PY:
The application's backend manages core operations through dedicated Flask routes that handle incoming GET and POST requests. It secures user sessions via built-in authentication, enforces input validation to maintain data integrity, and executes database queries to store users, ingredient definitions, and inventory records. Generated recipes are passed to your HTML template. Additionally, it integrates directly with the Gemini API to dynamically generate tailored recipes from validated user inputs.

#### DB:
d.db is small sqllite database that just serves the purpous and demand of this project.
schema.sql. consists of 3 tables. One for user him self wher is id(PK), name, hash. Than table for all available items that we support, storing the name and id(PK). Only those items can be added into the fridge later on. And lastly table that connects previous two. trough userid(FK), itemid(FK) and itemsspecid as PK, so we can track which items user has in his fridge. In this table we also store quntity of certain item.
pantry_list.sql is the whole list of avilible food items that can be added to thef ridge. Since I decided to use db for storing. I wanted to avoid inconsitenci, missspelings or slang names for diff food items. This way i minimize the risk of inconsistent data and user error.

#### INDEX:
On this page after opening the fridge by clicking on the picture user can add items into his fridge from the strandard list. The list can be extended but only in code. User chooses name of the ingredient, volume, metric and exp date. Al that is checked and than added into db.

#### FRIDGE:
This page displays all the items user added into his fridge.
Aim of this page is to "alert" or more likely to keep track of when is food in the fridge about to expire. So he can see and know what food is fresh, is about to expire and is expired as per legend in right top corner. 

#### CONSUME:
User can thorw out expired item or conusme item. And to do so he selects the item from his fridge from preselected options that are ordered. So their ranking is the same as in fridge page. So its easy to know which one to consume. After picking desired item volume metric and exp date are preselected for the user to limit unforced errors.

#### RECIPE, .env:
Instead of trying to come up with own solution to prevent wasting food. This page helps with utilizing items that are about to expire and saving tham before they go to waste. After clicking the button animation of loading is happening until response comes, gemini API is called and it delivers to the user a recipe with basic info and guide to prepare certain meal. Aim is to use as much as possible all items that are about to expire and for context iy uses all available items that are unexpired. I used fall back if that ensures in case of failiure first model it tryes secondfd and third one. So there is some stabillity in generating recipes. If all three fail, apology is rendered. This is mainly due to high demand on certain models, which is outside of my control or responsibility.

In order to make this work you need to have your own API key stored in file called .env. I used models that are available for free so anyone (at this very moment) can try. 

#### static:
styles.css from which I used first two from finance p.set. And restr is for image styling and form layout so its displayed next to each other when adding items to the fridge. And it keeps clean look troughout all submitting forms i used. There is a part for legend position and undercoloroing based on the lvl of expiration. And lastly i used custom css for the loading button animatioon. 

open and closed jpg are img of fridge that contributes the responsive user expirience when opening and closing dridge as in real life when adding items to the fridge.

#### APOLOGY, LOG IN, REGISTER, LAYOUT and HELEPRS.py:
I reused layout template from finance problem set as well as register, login and apology. 
From helpers.py I used apology and login_required function.

#### EXPLENATION:
Expiration period is set to 3 days. It prioritizes using food before its expiration date. It is general period and it is only for school project purposes only. In real life diff items have diff degradation over time. This is just simplyfied approach tom ake project work.

In code I distinguish between priority_ingredients and all_ingredients. Priority are those within 3 day exp period and all_ingredients are all that are fresh. So those exclude expired items with specific sql query that filters output.

Standardized names are just for data consisteny trough out whole app. It prevents typos, slang names and errors on users end. It makes sql querys easire to write and use. Iy acts as single source of truth. 
Units are EU metric style system since this is nomral to me. So it is a limitation for users using other metric systems.

I chose gemini free-tier model because I didnt want to pay any money to OpenAI for their api solution and also so anyone can try fro them self. Its quite easy to set up and fun to use. Since I encoutered errors of high demand on some models that my API calls i decided to use fallback cascade to ensure some stability. Otherwise the functionalitz when model is facing high demand would be useless. This way it tries 3 models and if all of them fail that you have to wait until the demand is lower. I specified that the output must be json style so its easier to display on recipe.html.

### Acknowledgments and use of AI:
During the development of this project, I utilized online developer resources such as Stack Overflow and GeeksforGeeks. During the development of Pantry Rescue, I used external AI tools, primarily ChatGPT and Google Gemini, as development assistants. I used these tools mainly for discussing implementation approaches, understanding unfamiliar libraries, identifying programming errors, and reviewing my existing code.

I generally approached AI assistance as a tutoring process, similar to CS50's rubber duck debugger, asking questions and seeking explanations rather than requesting the implementation of the entire project. However, some responses included code examples or suggested implementations, which I reviewed and incorporated or adapted where appropriate.

Where AI-generated code or techniques were incorporated, their use is acknowledged in the relevant source-code comments.

## Installation and Setup

Pantry Rescue is a web application developed using Python, Flask, SQLite, and the Google Gemini API. To run the application locally, Python and the required dependencies must be installed. An internet connection is required for AI recipe generation.

### 1. Download the project

Clone the GitHub repository or download the project files and navigate to the project directory.

### 2. Install Python dependencies

The `requirements.txt` file contains the external Python packages required by the application, including Flask for the web interface, CS50's SQL library for database operations, and Google's Gen AI SDK for recipe generation.

A Python virtual environment is recommended to keep the project's dependencies separate from other Python installations.

Create a virtual environment using `python -m venv .venv`.

On Windows PowerShell, activate it using `.\.venv\Scripts\Activate.ps1`. On Linux or macOS, use `source .venv/bin/activate`.

Install the required packages using:

`python -m pip install -r requirements.txt`

### 3. Configure the Gemini API key

The application uses the Google Gemini API to generate recipes based on ingredients stored in the user's fridge.

Each user running the project must obtain a Gemini API key from [Google AI Studio](https://aistudio.google.com/api-keys).

Create a file named `.env` in the root directory of the project and add the following environment variable:

`GEMINI_API_KEY=your_api_key_here`

Replace the placeholder with your own API key. The application uses `python-dotenv` to load this environment variable during initialization.

The `.env` file contains sensitive credentials and must not be committed to a public GitHub repository.

The selected Gemini models are intended to operate within Google's available free tier. Model availability, quotas, and pricing may change.

### 4. Initialize the database

Pantry Rescue uses SQLite to store user accounts, the catalogue of available ingredients, and the contents of each user's fridge.

The `schema.sql` file defines the database structure, while `pantry_list.sql` contains the predefined ingredient catalogue.

Before starting the application for the first time, create the SQLite database using `schema.sql` and populate the ingredient catalogue using `pantry_list.sql`.

The database filename must match the database connection configured in `app.py`.

### 5. Run the application

After installing the dependencies, configuring the API key, and initializing the database, start the Flask application from the project's root directory using:

`python -m flask --app app run`

By default, the development server is accessible at:

`http://127.0.0.1:5000`

Open this address in a web browser, register a user account, and begin adding ingredients to the fridge.

The application can then track expiration dates, manage available quantities, and generate recipes using the Gemini API.

### Platform compatibility

The application is developed in Python and Flask and is intended to run on Windows, Linux, and macOS, provided the required dependencies are installed.

The included `sqlite3.exe` utility is specific to Windows. On other operating systems, an equivalent SQLite command-line utility can be used to initialize the database.
