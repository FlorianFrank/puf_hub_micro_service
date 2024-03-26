import json

def load_app_config() -> dict:
    with open('config/general.json', 'r') as file:
        return json.loads(file.read())
