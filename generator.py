import secrets
import string

def generate_password(length=12, use_lower=True, use_upper=True, use_digits=True, use_symbols=True, must_include=""):

    pool = ""
    if use_lower:
        pool += string.ascii_lowercase
    if use_upper:
        pool += string.ascii_uppercase
    if use_digits:
        pool += string.digits
    if use_symbols:
        pool += string.punctuation
    if not pool:
        raise ValueError("At least one character type must be selected.")
    
    # Guarentee that the password includes the required characters
    guaranteed = list(must_include)
    
    if len(guaranteed) >= length:
        raise ValueError("'must_include' must be shorter than the password length.")
    # Fill the rest of the password length with random characters from the pool
    remaining  = length - len(guaranteed)
    random_chars = [secrets.choice(pool) for _ in range(remaining)]
    all_chars = guaranteed + random_chars
    secrets.SystemRandom().shuffle(all_chars)

    return ''.join(all_chars)


if __name__ =="__main__":
    while True:
        try:
            length = int(input("Enter password length: "))
            if length <= 0:
                print("Length must be a positive integer.")
                continue
            must_include = input("characters to guarantee (or press Enter to skip): ")
            password = generate_password(length, must_include=must_include)
            print("\n Generated password:", password)
            break
        except ValueError as e:
            print("Error:", e)