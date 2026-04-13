import json

def load_json_file():
    try:
        with open('data/recipes.json', 'r', encoding='utf-8') as file:
            return json.load(file)
    except FileNotFoundError:
        print("Datei nicht gefunden.")
        return {}
    except json.JSONDecodeError:
        print("Fehler im JSON.")
        return {}