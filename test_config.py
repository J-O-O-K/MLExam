from config import MISTRAL_MODEL, validate_config


validate_config()

print("Config loaded successfully.")
print("Model:", MISTRAL_MODEL)