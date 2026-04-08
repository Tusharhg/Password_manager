import json
import os


def load_vault(filepath="vault.json"):
    if not os.path.exists(filepath):
        return []

    try:
        with open(filepath, "r") as f:
            return json.load(f)
    except json.JSONDecodeError:
        print("⚠️ Vault file is corrupted. Resetting vault.")
        return []


def save_entry(site, username, password, filepath="vault.json"):
    vault = load_vault(filepath)

    vault.append({
        "site": site,
        "username": username,
        "password": password   # encrypted dict
    })

    with open(filepath, "w") as f:
        json.dump(vault, f, indent=4)

    print(f"✅ Entry for {site} saved successfully.")

def delete_entry(index, filepath="vault.json"):
    vault = load_vault(filepath)
    if 0 <= index < len(vault):
        removed = vault.pop(index)
        with open(filepath, "w") as f:
            json.dump(vault, f, indent=4)
        print(f"✅ Deleted entry for {removed['site']}")
    else:
        print("❌ Invalid index.")

def view_vault(filepath="vault.json"):
    vault = load_vault(filepath)

    if not vault:
        print("Vault is empty.")
        return

    print("\n🔐 Stored Entries:\n")
    for i, entry in enumerate(vault, start=1):
        print(f"{i}. Site: {entry['site']}")
        print(f"   Username: {entry['username']}")
        print(f"   Password (encrypted): {entry['password']}")
        print("-" * 30)


if __name__ == "__main__":
    save_entry("example.com", "user123", {"salt": "...", "ciphertext": "..."})
    view_vault()            