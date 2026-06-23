# ====================== INTERFAZ GRÁFICA (Tkinter) ======================
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from manager import PasswordManager
from models import PasswordEntry
from utils import generate_strong_password

class PasswordManagerGUI:
    """Clase principal de la interfaz gráfica"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🔐 Gestor de Contraseñas Seguro")
        self.root.geometry("900x600")
        
        self.manager: PasswordManager | None = None
        self.current_user = None
        
        self.show_login()
    
    def show_login(self):
        """Pantalla de login con contraseña maestra"""
        for widget in self.root.winfo_children():
            widget.destroy()
        
        frame = ttk.Frame(self.root, padding=20)
        frame.pack(expand=True)
        
        ttk.Label(frame, text="🔐 Gestor de Contraseñas", font=("Helvetica", 18, "bold")).pack(pady=20)
        ttk.Label(frame, text="Ingresa tu contraseña maestra:").pack(pady=5)
        
        password_entry = ttk.Entry(frame, show="*", width=30, font=("Helvetica", 12))
        password_entry.pack(pady=10)
        password_entry.focus()
        
        def login():
            master_pass = password_entry.get()
            if len(master_pass) < 6:
                messagebox.showerror("Error", "La contraseña maestra debe tener al menos 6 caracteres")
                return
            try:
                self.manager = PasswordManager(master_pass)
                self.show_main_window()
            except Exception as e:
                messagebox.showerror("Error", f"Error al iniciar: {e}")
        
        ttk.Button(frame, text="Entrar", command=login).pack(pady=10)
        ttk.Button(frame, text="Salir", command=self.root.quit).pack(pady=5)
        
        # Atajo Enter
        password_entry.bind("<Return>", lambda e: login())
    
    def show_main_window(self):
        """Ventana principal"""
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Toolbar
        toolbar = ttk.Frame(self.root)
        toolbar.pack(fill="x", padx=10, pady=5)
        
        ttk.Button(toolbar, text="➕ Añadir", command=self.add_password).pack(side="left", padx=5)
        ttk.Button(toolbar, text="🔍 Buscar", command=self.search_passwords).pack(side="left", padx=5)
        ttk.Button(toolbar, text="🔑 Generar", command=self.show_generator).pack(side="left", padx=5)
        ttk.Button(toolbar, text="Salir", command=self.root.quit).pack(side="right", padx=5)
        
        # Lista de contraseñas
        columns = ("Sitio", "Usuario", "Última modificación")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings")
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=250)
        
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        
        # Botones de acción
        action_frame = ttk.Frame(self.root)
        action_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Button(action_frame, text="Ver/Editar", command=self.view_entry).pack(side="left", padx=5)
        ttk.Button(action_frame, text="Eliminar", command=self.delete_entry).pack(side="left", padx=5)
        ttk.Button(action_frame, text="Copiar Contraseña", command=self.copy_password).pack(side="left", padx=5)
        
        self.refresh_list()
    
    def refresh_list(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        for entry in self.manager.get_all_entries():
            self.tree.insert("", "end", iid=entry.id, values=(
                entry.website,
                entry.username,
                entry.modified_at[:10]
            ))
    
    def add_password(self):
        self._show_entry_form("Añadir nueva contraseña")
    
    def view_entry(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Selecciona", "Por favor selecciona una entrada")
            return
        entry_id = selected[0]
        entry = self.manager.entries[entry_id]
        self._show_entry_form("Editar contraseña", entry)
    
    def _show_entry_form(self, title: str, entry: PasswordEntry | None = None):
        dialog = tk.Toplevel(self.root)
        dialog.title(title)
        dialog.geometry("500x400")
        dialog.grab_set()
        
        ttk.Label(dialog, text="Sitio web:").pack(pady=5, anchor="w", padx=20)
        website_entry = ttk.Entry(dialog, width=50)
        website_entry.pack(pady=5, padx=20)
        
        ttk.Label(dialog, text="Usuario:").pack(pady=5, anchor="w", padx=20)
        user_entry = ttk.Entry(dialog, width=50)
        user_entry.pack(pady=5, padx=20)
        
        ttk.Label(dialog, text="Contraseña:").pack(pady=5, anchor="w", padx=20)
        pass_frame = ttk.Frame(dialog)
        pass_frame.pack(pady=5, padx=20, fill="x")
        
        password_entry = ttk.Entry(pass_frame, show="*", width=40)
        password_entry.pack(side="left", padx=(0,5))
        
        def generate_in_form():
            password_entry.delete(0, tk.END)
            password_entry.insert(0, generate_strong_password())
        
        ttk.Button(pass_frame, text="Generar", command=generate_in_form).pack(side="left")
        
        ttk.Label(dialog, text="Notas:").pack(pady=5, anchor="w", padx=20)
        notes_text = tk.Text(dialog, height=6, width=50)
        notes_text.pack(pady=5, padx=20)
        
        if entry:
            website_entry.insert(0, entry.website)
            user_entry.insert(0, entry.username)
            password_entry.insert(0, entry.password)
            notes_text.insert("1.0", entry.notes)
        
        def save():
            try:
                website = website_entry.get().strip()
                username = user_entry.get().strip()
                password = password_entry.get().strip()
                notes = notes_text.get("1.0", tk.END).strip()
                
                if not all([website, username, password]):
                    messagebox.showerror("Error", "Todos los campos son obligatorios")
                    return
                
                if not PasswordEntry.validate_password(password):
                    messagebox.showerror("Error", 
                        "La contraseña debe tener:\n• Mínimo 8 caracteres\n• Al menos 1 mayúscula\n• Al menos 1 número\n• Al menos 1 carácter especial")
                    return
                
                if entry:  # editar
                    self.manager.update_entry(entry.id, 
                                           website=website,
                                           username=username,
                                           password=password,
                                           notes=notes)
                else:  # nuevo
                    self.manager.add_entry(website, username, password, notes)
                
                self.refresh_list()
                dialog.destroy()
                messagebox.showinfo("Éxito", "Guardado correctamente")
            except Exception as e:
                messagebox.showerror("Error", str(e))
        
        ttk.Button(dialog, text="Guardar", command=save).pack(pady=20)
    
    def delete_entry(self):
        selected = self.tree.selection()
        if not selected:
            return
        if messagebox.askyesno("Confirmar", "¿Eliminar esta contraseña?"):
            self.manager.delete_entry(selected[0])
            self.refresh_list()
    
    def copy_password(self):
        selected = self.tree.selection()
        if not selected:
            return
        entry = self.manager.entries[selected[0]]
        self.root.clipboard_clear()
        self.root.clipboard_append(entry.password)
        messagebox.showinfo("Copiado", "Contraseña copiada al portapapeles")
    
    def search_passwords(self):
        query = simpledialog.askstring("Buscar", "Introduce término de búsqueda:")
        if not query:
            return
        results = self.manager.search(query)
        # Mostrar solo resultados
        for item in self.tree.get_children():
            self.tree.delete(item)
        for entry in results:
            self.tree.insert("", "end", iid=entry.id, values=(
                entry.website, entry.username, entry.modified_at[:10]
            ))
    
    def show_generator(self):
        password = generate_strong_password()
        messagebox.showinfo("Contraseña Generada", 
                          f"Contraseña segura generada:\n\n{password}\n\n"
                          "¡Cópiala antes de cerrar esta ventana!")
    
    def run(self):
        self.root.mainloop()


