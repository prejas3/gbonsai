# gbonsai/config.py

import configparser
import os

CONFIG_DIR = os.path.join(os.path.expanduser("~"), ".config", "gbonsai")
CONFIG_PATH = os.path.join(CONFIG_DIR, "config.ini")

DEFAULT_CONFIG = {
    'seed': 'random',
    'max_age': '250',
    'growth_speed': '10.0'
}

_config_cache = None

def get_config():
    global _config_cache
    if _config_cache is not None:
        return _config_cache

    config = configparser.ConfigParser()

    # Jeśli plik nie istnieje, twórz go z domyślnymi wartościami
    if not os.path.exists(CONFIG_PATH):
        config['bonsai'] = DEFAULT_CONFIG.copy()
        os.makedirs(CONFIG_DIR, exist_ok=True)
        with open(CONFIG_PATH, 'w') as configfile:
            config.write(configfile)
    else:
        config.read(CONFIG_PATH)
        # Uzupełnij brakujące sekcje/klucze
        if 'bonsai' not in config:
            config['bonsai'] = {}

        changed = False
        for key, value in DEFAULT_CONFIG.items():
            if key not in config['bonsai']:
                config['bonsai'][key] = value
                changed = True

        if changed:
            with open(CONFIG_PATH, 'w') as configfile:
                config.write(configfile)

    _config_cache = config
    return config

def open_config_editor():
    """Otwiera plik konfiguracyjny w domyślnym edytorze terminalowym."""
    editor = os.getenv('EDITOR', 'nano')
    os.system(f"{editor} {CONFIG_PATH}")
