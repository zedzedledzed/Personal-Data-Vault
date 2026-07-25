import os
import json
import base64
import hashlib
import tkinter as tk
from tkinter import simpledialog, messagebox
from cryptography.fernet import Fernet

VAULT_FILE = "vault.json"
MASTER_FILE = "master.key"


def save_master_password(password):
    hashed = hashlib.sha256(password.encode()).hexdigest()
    with open(MASTER_FILE, "w") as file:
        file.write(hashed)


def verify_master_password(password):
    if not os.path.exists(MASTER_FILE):
        return False
    with open(MASTER_FILE, "r") as file:
        saved_hash = file.read()
    entered_hash = hashlib.sha256(password.encode()).hexdigest()
    return entered_hash == saved_hash


def forgot_password():
    confirm = messagebox.askyesno(
        "Forgot Password",
        "⚠️ This will erase your vault and all saved entries.\n\nDo you want to continue?"
    )
    if confirm:
        if os.path.exists(MASTER_FILE):
            os.remove(MASTER_FILE)
        if os.path.exists(VAULT_FILE):
            os.remove(VAULT_FILE)
        messagebox.showinfo("Reset", "Vault reset. Please restart and create a new password.")
        exit()


class PersonalDataVault:
    def __init__(self, password):
        self.password = password
        self.key = self.generate_key(password)
        self.cipher = Fernet(self.key)
        self.data = self.load_vault()

    def generate_key(self, password):
        hashed = hashlib.sha256(password.encode()).digest()
        return base64.urlsafe_b64encode(hashed)

    def load_vault(self):
        if not os.path.exists(VAULT_FILE):
            return {}
        try:
            with open(VAULT_FILE, "r") as file:
                encrypted_data = json.load(file)
            decrypted = {}
            for key, value in encrypted_data.items():
                decrypted[key] = self.cipher.decrypt(value.encode()).decode()
            return decrypted
        except Exception:
            messagebox.showerror("Error", "Incorrect password or corrupted vault.")
            exit()

    def save_vault(self):
        encrypted = {}
        for key, value in self.data.items():
            encrypted[key] = self.cipher.encrypt(value.encode()).decode()
        with open(VAULT_FILE, "w") as file:
            json.dump(encrypted, file, indent=4)

    def add_entry(self):
        key = simpledialog.askstring("Add Entry", "Enter entry name:")
        if not key:
            return
        value = simpledialog.askstring("Add Entry", "Enter secret data:")
        if value is None:
            return
        self.data[key] = value
        self.save_vault()
        messagebox.showinfo("Success", "Entry added successfully.")

    def view_entry(self):
        key = simpledialog.askstring("View Entry", "Enter entry name:")
        if key in self.data:
            messagebox.showinfo("Entry Found", f"{key}\n\n{self.data[key]}")
        else:
            messagebox.showerror("Not Found", "Entry not found.")

    def list_entries(self):
        if not self.data:
            messagebox.showinfo("Vault", "Vault is empty.")
            return
        entries = "\n".join(self.data.keys())
        messagebox.showinfo("Saved Entries", entries)

    def delete_entry(self):
        key = simpledialog.askstring("Delete Entry", "Enter entry name:")
        if key in self.data:
            confirm = messagebox.askyesno("Confirm Delete", f"Delete '{key}'?")
            if confirm:
                del self.data[key]
                self.save_vault()
                messagebox.showinfo("Success", "Entry deleted successfully.")
        else:
            messagebox.showerror("Not Found", "Entry not found.")

    def change_password(self):
        old = simpledialog.askstring("Change Password", "Enter old password:", show="*")
        if not verify_master_password(old):
            messagebox.showerror("Error", "Old password incorrect.")
            return
        new = simpledialog.askstring("Change Password", "Enter new password:", show="*")
        confirm = simpledialog.askstring("Change Password", "Confirm new password:", show="*")
        if new != confirm:
            messagebox.showerror("Error", "Passwords do not match.")
            return
        if len(new) < 6:
            messagebox.showerror("Error", "Password must be at least 6 characters.")
            return
        # Re-encrypt vault with new password
        new_vault = PersonalDataVault(new)
        new_vault.data = self.data
        new_vault.save_vault()
        save_master_password(new)
        messagebox.showinfo("Success", "Password changed successfully!")

    def menu(self):
        while True:
            choice = simpledialog.askstring(
                "PERSONAL DATA VAULT",
                "1. Add Entry\n"
                "2. View Entry\n"
                "3. List Entries\n"
                "4. Delete Entry\n"
                "5. Change Password\n"
                "6. Forgot Password (Reset)\n"
                "7. Exit\n\n"
                "Choose an option:"
            )
            if choice is None:
                break
            if choice == "1":
                self.add_entry()
            elif choice == "2":
                self.view_entry()
            elif choice == "3":
                self.list_entries()
            elif choice == "4":
                self.delete_entry()
            elif choice == "5":
                self.change_password()
            elif choice == "6":
                forgot_password()
            elif choice == "7":
                messagebox.showinfo("Goodbye", "Vault closed securely.")
                break
            else:
                messagebox.showerror("Invalid Option", "Please enter a number from 1 to 7.")


# ---------------- MAIN PROGRAM ----------------
if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()   # hide the blank Tk window

    messagebox.showinfo("Personal Data Vault", "Welcome to Personal Data Vault")

    if not os.path.exists(MASTER_FILE):
        master_password = simpledialog.askstring("Setup", "Create master password:", show="*")
        confirm = simpledialog.askstring("Setup", "Confirm master password:", show="*")
        if not master_password or master_password != confirm:
            messagebox.showerror("Error", "Passwords do not match or empty.")
            exit()
        if len(master_password) < 6:
            messagebox.showerror("Error", "Password must be at least 6 characters.")
            exit()
        save_master_password(master_password)
        messagebox.showinfo("Success", "Vault created successfully!")
    else:
        master_password = simpledialog.askstring("Login", "Enter master password:", show="*")
        if not verify_master_password(master_password):
            forgot = messagebox.askyesno("Login Failed", "Incorrect password.\n\nForgot password?")
            if forgot:
                forgot_password()
            else:
                exit()

    vault = PersonalDataVault(master_password)
    vault.menu()