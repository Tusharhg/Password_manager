from generator import generate_password
from vault import save_entry, load_vault, delete_entry  # Added delete_entry
from crypto import encrypt_data, decrypt_data
import getpass

def main():
    while True:
        print("\n==== Password Manager ====")
        print("1. Generate password")
        print("2. Save a password")
        print("3. View vault")
        print("4. Delete a password")  # Added this
        print("5. Exit")               # Updated index to 5

        choice = input("\nChoose an option: ")

        # 🔹 OPTION 1: Generate password
        if choice == "1":
            try:
                length = int(input("Enter password length: "))
                if length < 4:
                    print("❌ Password length should be at least 4")
                    continue

                password = generate_password(length)
                print("Generated Password:", password)

                # --- NEW LOGIC ADDED HERE ---
                save = input("Save this password? (y/n): ").strip().lower()
                if save == "y":
                    site = input("Enter site name: ").strip()
                    username = input("Enter username: ").strip()
                    master = getpass.getpass("Enter master password: ")
                    encrypted = encrypt_data(password, master)
                    save_entry(site, username, encrypted)
                    print("✅ Password saved successfully!")
                # ----------------------------

            except ValueError:
                print("❌ Please enter a valid number.")

        # 🔹 OPTION 2: Save password
        elif choice == "2":
            try:
                site = input("Enter site name: ").strip()
                username = input("Enter username: ").strip()
                password = getpass.getpass("Enter password: ")

                if not site or not username or not password:
                    print("❌ Fields cannot be empty")
                    continue

                master = getpass.getpass("Enter master password: ") # Added master password input for encryption
                encrypted = encrypt_data(password, master)
                save_entry(site, username, encrypted)
                print("✅ Password saved successfully!")

            except Exception as e:
                print("❌ Error:", e)

        # 🔹 OPTION 3: View vault
        elif choice == "3":
            try:
                vault = load_vault()
                if not vault:
                    print("Vault is empty.")
                    continue

                master = getpass.getpass("Enter master password: ")
                print("\n🔐 Stored Passwords:\n")
                for entry in vault:
                    try:
                        decrypted_password = decrypt_data(entry["password"], master)
                        print(f"Site: {entry['site']}")
                        print(f"Username: {entry['username']}")
                        print(f"Password: {decrypted_password}")
                        print("-" * 30)
                    except Exception:
                        print(f"⚠️ Could not decrypt entry for {entry['site']} (wrong password?)")
            except Exception as e:
                print("❌ Error:", e)

        # 🔹 OPTION 4: Delete entry (NEW BRANCH)
        elif choice == "4":
            site_to_delete = input("Enter site name to delete: ").strip()
            if site_to_delete:
                confirm = input(f"Are you sure you want to delete {site_to_delete}? (y/n): ").lower()
                if confirm == "y":
                    delete_entry(site_to_delete)
                    print(f"🗑️ Entry for {site_to_delete} deleted.")
            else:
                print("❌ Site name cannot be empty.")

        # 🔹 OPTION 5: Exit
        elif choice == "5":
            print("Goodbye!")
            break

        else:
            print("Invalid option, try again.")

if __name__ == "__main__":
    main()
