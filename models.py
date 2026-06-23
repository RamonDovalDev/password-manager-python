# ====================== CAPA DE DATOS Y POO PURA ======================

from datetime import datetime

class Entry:
    """ Clase basse para cualquier entrada """
    def __init__(self, entry_id: str):
        self._id = entry_id # Encapsulamiento

    @property # Propiedad de solo lectura
    def id(self):
        return self._id
    
    def to_dict(self):
        """ Método polimórfico; cada subclase convertirá diccionario a su manera """
        raise NotImplementedError("Subclase debe implemente to-dict()")

class PasswordEntry(Entry):
    """ Representa una entrada de contraseña (hereda de Entry) """
    def __init__(self, entry_id: str, website: str, username: str, password: str, notes: str = ""):
        super().__init__(entry_id)
        self._website = website
        self._username = username
        self._password = password
        self._notes = notes
        self._created_at = datetime.now().isoformat()
        self._modified_at = self._created_at

    # ==================== PROPERTIES (Encapsulamiento, para leer las propiedades de forma segura) ====================
    @property
    def website(self):
        return self._website
    
    @property
    def username(self):
        return self._username
    
    @property
    def password(self):
        return self._password
    
    @password.setter
    def password(self, new_password: str):
        if self.validate_password(new_password):
            self._password = new_password
            self._modified_at = datetime.now().isoformat()
        else: 
            raise ValueError("La contraseña no cumple con los requisitos de seguridad")
        
    @property
    def notes(self):
        return self._notes
    
    @property
    def created_at(self):
        return self._created_at
    
    @property
    def modified_at(self):
        return self._modified_at

    # ==================== MÉTODOS ====================
    @staticmethod
    def validate_password(password: str) -> bool:
        """Valida que la contraseña cumpla los requisitos"""
        if len(password) < 8:
            return False
        if not any(c.isupper() for c in password):
            return False
        if not any(c.isdigit() for c in password):
            return False
        if not any(c in "!@#$%^&*()_+-=[]{}|;:,.<>/?~" for c in password):
            return False
        return True
    
    # Para guardar cuentas en un archivo plano (JSON) tenemos los traductores "to-dict()" y "from_dict()"
    def to_dict(self):
        """Polimorfismo: convierte la entrada a diccionario"""
        return {
            "id": self.id,
            "website": self.website,
            "username": self.username,
            "password": self.password,
            "notes": self.notes,
            "created_at": self.created_at,
            "modified_at": self.modified_at
        }
    
    @classmethod
    def from_dict(cls, data: dict):
        """Crea una instancia desde diccionario"""
        entry = cls(
            data["id"],
            data["website"],
            data["username"],
            data["password"],
            data.get("notes", "")
        )
        entry._created_at = data.get("created_at", datetime.now().isoformat())
        entry._modified_at = data.get("modified_at", datetime.now().isoformat())
        return entry



