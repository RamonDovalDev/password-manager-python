# ====================== GENERADOR DE CONTRASEÑAS ======================

import string
import random
from models import PasswordEntry

def generate_strong_password(length: int = 16) -> str:
    """ Genera una constraseña fuerte """
    characters = string.ascii_letters + string.digits + "!@#$%^&*()_+-=[]{}|;:,.<>/?~"

    while True:
        password = ''.join(random.choice(characters) for _ in range(length))
        if PasswordEntry.validate_password(password):
            return password
