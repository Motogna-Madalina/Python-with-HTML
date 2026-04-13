from flask import Flask, render_template, request, redirect
from data.load_data import load_json_file
from data.e_save_recipes import save_recipes
import os

app = Flask(__name__)

UPLOAD_FOLDER = os.path.join('static', 'images')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

all_recipes = load_json_file()

@app.route("/")
def home():
    return render_template("index.html", recipes=all_recipes, view="all", search_results=None)

# C - Add recipe
@app.route("/add", methods=["POST"])
def add():
    name = request.form["name"].strip()
    ingredients = request.form["ingredients"].split(",")
    instructions = request.form["instructions"].strip()

    image_filename = "default.jpg"
    if "image" in request.files:
        file = request.files["image"]
        if file and file.filename != "":
            ext = file.filename.rsplit(".", 1)[-1].lower()
            safe_name = name.lower().replace(" ", "_") + "." + ext
            file.save(os.path.join(UPLOAD_FOLDER, safe_name))
            image_filename = safe_name

    if name and instructions:
        all_recipes[name] = {
            "zutaten": [i.strip() for i in ingredients if i.strip()],
            "anleitung": instructions,
            "image": image_filename
        }
        save_recipes(all_recipes)
    return redirect("/")

# D - Delete recipe
@app.route("/delete/<name>")
def delete(name):
    if name in all_recipes:
        del all_recipes[name]
        save_recipes(all_recipes)
    return redirect("/")

# G - Edit recipe (show form)
@app.route("/edit/<name>")
def edit_form(name):
    if name in all_recipes:
        return render_template("index.html", recipes=all_recipes, view="edit",
                               edit_name=name, edit_recipe=all_recipes[name], search_results=None)
    return redirect("/")

# G - Edit recipe (save)
@app.route("/edit/<name>", methods=["POST"])
def edit_save(name):
    if name in all_recipes:
        new_ingredients = request.form["ingredients"].split(",")
        new_instructions = request.form["instructions"].strip()
        all_recipes[name]["zutaten"] = [i.strip() for i in new_ingredients if i.strip()]
        all_recipes[name]["anleitung"] = new_instructions

        if "image" in request.files:
            file = request.files["image"]
            if file and file.filename != "":
                ext = file.filename.rsplit(".", 1)[-1].lower()
                safe_name = name.lower().replace(" ", "_") + "." + ext
                file.save(os.path.join(UPLOAD_FOLDER, safe_name))
                all_recipes[name]["image"] = safe_name

        save_recipes(all_recipes)
    return redirect("/")

# B - Search by ingredients
@app.route("/search", methods=["POST"])
def search():
    user_input = request.form["ingredients"].split(",")
    user_ing = [i.strip().split()[-1].lower() for i in user_input if i.strip()]

    results = {}
    for recipe, details in all_recipes.items():
        for ingredient in details.get("zutaten", []):
            last_word = ingredient.split()[-1].lower()
            if last_word in user_ing:
                results[recipe] = details
                break

    return render_template("index.html", recipes=all_recipes, view="search",
                           search_results=results, search_query=", ".join(user_ing))

if __name__ == "__main__":
    app.run(debug=True)
