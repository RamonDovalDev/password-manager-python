# ====================== GESTOR DE DATOS ======================

from models import PasswordEntry
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
import base64
import hashlib
import os
import json
from tkinter import messagebox
from datetime import datetime

class PasswordManager:
    """ Clase que gestiona todas las contraseñas """
    def __init__(self, master_password: str):
        self.entries: dict[str, PasswordEntry] = {} #
        self.master_password = master_password
        self.key = self._derive_key(master_password)
        self.cipher = Fernet(self.key)
        self.file_path = "password.enc"
        self.load_entries()

    def _derive_key(self, password: str) -> bytes:
        # El "salt" idealmente se genera una vez y se guarda en un archivo aparte
        salt = b'un_salt_fijo_y_secreto_de_16_bytes' 

        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000, # Repite el proceso 100,000 veces para que sea lento y seguro contra ataques
        )
        # Fernet exige que la clave de 32 bytes esté codificada en Base64 URL-safe
        return base64.urlsafe_b64encode(kdf.derive(password.encode()))
    
    # Cargar datos
    def load_entries(self):
        """ Carga las contraseñas desde el archivo cifrado """
        if os.path.exists(self.file_path):
            try:
                with open(self.file_path, "rb") as f:
                    encrypted_data = f.read()
                decrypted = self.cipher.decrypt(encrypted_data)
                data = json.loads(decrypted)
                for entry_data in data:
                    entry = PasswordEntry.from_dict(entry_data)
                    self.entries[entry.id] = entry
            except Exception as e:
                messagebox.showwarning("Advertencia", "No se pudo descifrar el archivo o está corrupto")
    
    # Guardar datos
    def save_entries(self):
        """ Guarda las contraseñas cifradas """
        data = [entry.to_dict() for entry in self.entries.values()]
        encrypted = self.cipher.encrypt(json.dumps(data).encode())
        with open(self.file_path, "wb") as f:
            f.write(encrypted)

    # Operaciones CRUD
    # 1. Añadir entrada
    def add_entry(self, website: str, username: str, password: str, notes: str = ""):
        """ Añade una entrada con un identificador único """
        entry_id = hashlib.md5(f"{website}{username}".encode()).hexdigest()[:12]
        if entry_id in self.entries:
            raise ValueError("Ya existe una entrada para este sitio/usuario")
        
        entry = PasswordEntry(entry_id, website, username, password, notes)
        self.entries[entry_id] = entry
        self.save_entries()
        return entry
    
    # 2. Buscar todas entradas 
    def get_all_entries(self):
        return list(self.entries.values())
    
    # 3. Motor de búsqueda
    def search(self, query: str):
        """ Buscador interno de la aplicacion """
        query = query.lower()
        return [e for e in self.entries.values() if query in e.website.lower() or query in e.username.lower()]
    
    # 4. Borrar entrada
    def delete_entry(self, entry_id: str):
        """ Busca el ID único y lo elimina """
        if entry_id in self.entries:
            del self.entries[entry_id]
            self.save_entries()

    # 5. Actualizar/editar entrada
    def update_entry(self, entry_id: str, **kwargs):
        if entry_id in self.entries:
            entry = self.entries[entry_id]
            for key, value in kwargs.items():
                if key == "password":
                    entry.password = value  # usa el setter con validación
                elif hasattr(entry, f"_{key}"):
                    setattr(entry, f"_{key}", value)
            entry._modified_at = datetime.now().isoformat()
            self.save_entries()




        