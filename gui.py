import tkinter as tk
from tkinter import ttk, messagebox
from generator import generate_password
from vault import save_entry, load_vault, delete_entry
from crypto import encrypt_data, decrypt_data


# ============ MAIN APP ============
class PasswordManagerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Password Manager")
        self.root.geometry("500x550")
        try:
            icon = tk.PhotoImage(file="logo.png")
            self.root.iconphoto(True, icon)
        except Exception:
            pass  # if logo missing, app still runs fine
        self.root.resizable(False, False)

        # Notebook = tabbed interface
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # Build each tab
        self.build_generate_tab()
        self.build_save_tab()
        self.build_vault_tab()

    # ============ TAB 1: GENERATE ============
    def build_generate_tab(self):
        frame = ttk.Frame(self.notebook, padding=20)
        self.notebook.add(frame, text="Generate")

        # Length
        ttk.Label(frame, text="Password Length:").grid(row=0, column=0, sticky="w", pady=5)
        self.length_var = tk.IntVar(value=12)
        ttk.Spinbox(frame, from_=4, to=64, textvariable=self.length_var, width=10).grid(row=0, column=1, sticky="w")

        # Checkboxes
        self.use_upper = tk.BooleanVar(value=True)
        self.use_lower = tk.BooleanVar(value=True)
        self.use_digits = tk.BooleanVar(value=True)
        self.use_symbols = tk.BooleanVar(value=True)

        ttk.Checkbutton(frame, text="Uppercase (A-Z)", variable=self.use_upper).grid(row=1, column=0, sticky="w", pady=2)
        ttk.Checkbutton(frame, text="Lowercase (a-z)", variable=self.use_lower).grid(row=2, column=0, sticky="w", pady=2)
        ttk.Checkbutton(frame, text="Digits (0-9)", variable=self.use_digits).grid(row=3, column=0, sticky="w", pady=2)
        ttk.Checkbutton(frame, text="Symbols (!@#$)", variable=self.use_symbols).grid(row=4, column=0, sticky="w", pady=2)

        # Must include
        ttk.Label(frame, text="Must Include:").grid(row=5, column=0, sticky="w", pady=5)
        self.must_include_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.must_include_var, width=30).grid(row=5, column=1, sticky="w")

        # Generate button
        ttk.Button(frame, text="Generate", command=self.generate_password).grid(row=6, column=0, columnspan=2, pady=10)

        # Result
        ttk.Label(frame, text="Generated Password:").grid(row=7, column=0, sticky="w")
        self.generated_pw = tk.StringVar()
        ttk.Entry(frame, textvariable=self.generated_pw, width=35, state="readonly").grid(row=7, column=1, sticky="w")

        # Copy button
        ttk.Button(frame, text="Copy", command=self.copy_password).grid(row=8, column=0, columnspan=2, pady=5)

        # Save generated password
        ttk.Button(frame, text="Save this Password", command=self.prefill_save).grid(row=9, column=0, columnspan=2, pady=5)

    def generate_password(self):
        try:
            length = self.length_var.get()
            must_include = self.must_include_var.get()

            password = generate_password(
                length=length,
                use_upper=self.use_upper.get(),
                use_lower=self.use_lower.get(),
                use_digits=self.use_digits.get(),
                use_symbols=self.use_symbols.get(),
                must_include=must_include
            )
            self.generated_pw.set(password)

        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def copy_password(self):
        pw = self.generated_pw.get()
        if pw:
            self.root.clipboard_clear()
            self.root.clipboard_append(pw)
            messagebox.showinfo("Copied", "Password copied to clipboard!")
        else:
            messagebox.showwarning("Warning", "No password to copy.")

    def prefill_save(self):
        pw = self.generated_pw.get()
        if not pw:
            messagebox.showwarning("Warning", "Generate a password first.")
            return
        # Switch to save tab and prefill password
        self.save_pw_var.set(pw)
        self.notebook.select(1)

    # ============ TAB 2: SAVE ============
    def build_save_tab(self):
        frame = ttk.Frame(self.notebook, padding=20)
        self.notebook.add(frame, text="Save Password")

        ttk.Label(frame, text="Site:").grid(row=0, column=0, sticky="w", pady=5)
        self.save_site_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.save_site_var, width=30).grid(row=0, column=1, sticky="w")

        ttk.Label(frame, text="Username:").grid(row=1, column=0, sticky="w", pady=5)
        self.save_user_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.save_user_var, width=30).grid(row=1, column=1, sticky="w")

        ttk.Label(frame, text="Password:").grid(row=2, column=0, sticky="w", pady=5)
        self.save_pw_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.save_pw_var, width=30, show="*").grid(row=2, column=1, sticky="w")

        ttk.Label(frame, text="Master Password:").grid(row=3, column=0, sticky="w", pady=5)
        self.save_master_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.save_master_var, width=30, show="*").grid(row=3, column=1, sticky="w")

        ttk.Button(frame, text="Save", command=self.save_password).grid(row=4, column=0, columnspan=2, pady=15)

    def save_password(self):
        site = self.save_site_var.get().strip()
        username = self.save_user_var.get().strip()
        password = self.save_pw_var.get()
        master = self.save_master_var.get()

        if not site or not username or not password or not master:
            messagebox.showwarning("Missing Fields", "All fields are required.")
            return

        try:
            encrypted = encrypt_data(password, master)
            save_entry(site, username, encrypted)

            messagebox.showinfo("Saved", f"Password for {site} saved!")

            # Clear fields
            self.save_site_var.set("")
            self.save_user_var.set("")
            self.save_pw_var.set("")
            self.save_master_var.set("")

        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ============ TAB 3: VAULT ============
    def build_vault_tab(self):
        frame = ttk.Frame(self.notebook, padding=20)
        self.notebook.add(frame, text="Vault")

        # Master password entry
        ttk.Label(frame, text="Master Password:").grid(row=0, column=0, sticky="w", pady=5)
        self.vault_master_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.vault_master_var, width=25, show="*").grid(row=0, column=1, sticky="w")

        ttk.Button(frame, text="Load Vault", command=self.load_vault).grid(row=0, column=2, padx=5)

        # Treeview table
        columns = ("site", "username", "password")
        self.tree = ttk.Treeview(frame, columns=columns, show="headings", height=10)
        self.tree.heading("site", text="Site")
        self.tree.heading("username", text="Username")
        self.tree.heading("password", text="Password")
        self.tree.column("site", width=120)
        self.tree.column("username", width=120)
        self.tree.column("password", width=180)
        self.tree.grid(row=1, column=0, columnspan=3, pady=10)

        # Delete button
        ttk.Button(frame, text="Delete Selected", command=self.delete_selected).grid(row=2, column=0, columnspan=3, pady=5)

    def load_vault(self):
        master = self.vault_master_var.get()
        if not master:
            messagebox.showwarning("Missing", "Enter master password first.")
            return

        vault = load_vault()

        # Clear existing rows
        for row in self.tree.get_children():
            self.tree.delete(row)

        if not vault:
            messagebox.showinfo("Vault", "Vault is empty.")
            return

        for entry in vault:
            try:
                decrypted = decrypt_data(entry["password"], master)
                self.tree.insert("", "end", values=(entry["site"], entry["username"], decrypted))
            except Exception:
                self.tree.insert("", "end", values=(entry["site"], entry["username"], "❌ Wrong password"))

    def delete_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("None Selected", "Select an entry to delete.")
            return

        index = self.tree.index(selected[0])

        confirm = messagebox.askyesno("Confirm", "Delete this entry?")
        if confirm:
            delete_entry(index)
            self.load_vault()


# ============ RUN ============
if __name__ == "__main__":
    root = tk.Tk()
    app = PasswordManagerApp(root)
    root.mainloop()
