from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
from colorama import Fore, Style, init
import os
import time
import base64
import logging
from getpass import getpass
from prompt_toolkit import prompt
from prompt_toolkit.completion import WordCompleter
from prompt_toolkit.styles import Style as PTStyle
from tqdm import tqdm
import argparse

init(autoreset=True)

# Configurable
CUSTOM_EXT = ".secure"  # Changed from .cry for professionalism
CHUNK_SIZE = 1024 * 1024  # 1MB chunks for large files
PBKDF_ITERATIONS = 100000  # High for security
LOG_FILE = "Ghostcry_log.txt"

# Setup logging
logging.basicConfig(filename=LOG_FILE, level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# ---------------- Key Derivation ----------------
def derive_key(password, salt=None):
    if salt is None:
        salt = os.urandom(16)
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=PBKDF_ITERATIONS,
        backend=default_backend()
    )
    key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
    return key, salt

# ---------------- Secure Delete ----------------
def secure_delete(filename):
    try:
        with open(filename, "ba+") as f:
            length = f.tell()
            f.seek(0)
            f.write(os.urandom(length))
        os.remove(filename)
        logging.info(f"Securely deleted: {filename}")
    except Exception as e:
        logging.error(f"Secure delete failed for {filename}: {e}")
        print(Fore.RED + f"[-] Secure delete failed: {e}")

# ---------------- Encrypt File ----------------
def encrypt_file(filename, password, delete_original=False):
    try:
        key, salt = derive_key(password)
        cipher = Fernet(key)
        file_size = os.path.getsize(filename)
        new_file = filename + CUSTOM_EXT
        with open(filename, "rb") as f_in, open(new_file, "wb") as f_out:
            f_out.write(salt)  # Prepend salt to encrypted file
            with tqdm(total=file_size, unit='B', unit_scale=True, desc="Encrypting " + os.path.basename(filename)) as pbar:
                while chunk := f_in.read(CHUNK_SIZE):
                    encrypted_chunk = cipher.encrypt(chunk)
                    f_out.write(encrypted_chunk)
                    pbar.update(len(chunk))
        logging.info(f"Encrypted: {filename} -> {new_file}")
        print(Fore.GREEN + f"[+] Encrypted: {new_file}")
        if delete_original:
            secure_delete(filename)
            print(Fore.YELLOW + "[!] Original securely deleted")
    except Exception as e:
        logging.error(f"Encryption failed for {filename}: {e}")
        print(Fore.RED + f"[-] Encryption error: {e}")

# ---------------- Decrypt File ----------------
def decrypt_file(filename, password):
    try:
        with open(filename, "rb") as f:
            salt = f.read(16)  # Read prepended salt
            encrypted_data = f.read()
        key, _ = derive_key(password, salt)
        cipher = Fernet(key)
        decrypted = cipher.decrypt(encrypted_data)
        new_file = filename.replace(CUSTOM_EXT, "") if filename.endswith(CUSTOM_EXT) else "decrypted_" + filename
        with open(new_file, "wb") as f:
            f.write(decrypted)
        logging.info(f"Decrypted: {filename} -> {new_file}")
        print(Fore.GREEN + f"[+] Decrypted: {new_file}")
    except InvalidToken:
        logging.error(f"Decryption failed for {filename}: Invalid token")
        print(Fore.RED + "[-] Wrong password! Decryption failed")
    except Exception as e:
        logging.error(f"Decryption failed for {filename}: {e}")
        print(Fore.RED + f"[-] Decryption error: {e}")

# ---------------- Process Directory ----------------
def process_directory(path, action, password, delete_original=False):
    for root, dirs, files in os.walk(path):
        for file in files:
            full_path = os.path.join(root, file)
            if action == "encrypt" and not full_path.endswith(CUSTOM_EXT):
                encrypt_file(full_path, password, delete_original)
            elif action == "decrypt" and full_path.endswith(CUSTOM_EXT):
                decrypt_file(full_path, password)

# ---------------- File/Dir Selector ----------------
def select_path(is_dir=False):
    if is_dir:
        paths = [d for d in os.listdir('.') if os.path.isdir(d)]
        prompt_text = 'Select directory: '
    else:
        paths = [f for f in os.listdir('.') if os.path.isfile(f)]
        prompt_text = 'Select file: '
    if not paths:
        print(Fore.RED + "[-] No items found.")
        return None
    completer = WordCompleter(paths, ignore_case=True)
    style = PTStyle.from_dict({'prompt': 'ansiblue bold'})
    path = prompt([('class:prompt', prompt_text)], completer=completer, style=style)
    if os.path.exists(path):
        return path
    print(Fore.RED + "[-] Not found.")
    return select_path(is_dir)

# ---------------- Banner ----------------
def banner():
    print(Fore.CYAN + Style.BRIGHT + """
 ██████╗ ██╗  ██╗ ██████╗ ███████╗████████╗ ██████╗██████╗ ██╗   ██╗
██╔════╝ ██║  ██║██╔═══██╗██╔════╝╚══██╔══╝██╔════╝██╔══██╗╚██╗ ██╔╝
██║  ███╗███████║██║   ██║███████╗   ██║   ██║     ██████╔╝ ╚████╔╝ 
██║   ██║██╔══██║██║   ██║╚════██║   ██║   ██║     ██╔══██╗  ╚██╔╝  
╚██████╔╝██║  ██║╚██████╔╝███████║   ██║   ╚██████╗██║  ██║   ██║    
 ╚═════╝ ╚═╝  ╚═╝ ╚═════╝ ╚══════╝   ╚═╝    ╚═════╝╚═╝  ╚═╝   ╚═╝   
    Professional Secure File Crypto Tool - For Organizational Use
    """)
    print(Fore.YELLOW + "[!] Use responsibly. Encryption is for data protection only.")

# ---------------- Interactive Mode ----------------
def interactive_mode():
    banner()
    while True:
        print(Fore.GREEN + "[1] Encrypt File/Dir")
        print(Fore.GREEN + "[2] Decrypt File/Dir\n")
        choice = input("Select option (1/2): ").strip()
        if choice in ["1", "2"]:
            break
    action = "encrypt" if choice == "1" else "decrypt"
    is_dir = input("Process directory? (y/n): ").strip().lower() == "y"
    path = select_path(is_dir)
    if not path:
        return
    password = getpass("Enter password: ")
    if action == "encrypt":
        delete = input(Fore.YELLOW + "Securely delete originals? (y/n - WARNING: Irreversible!): ").strip().lower() == "y"
    else:
        delete = False
    if is_dir:
        process_directory(path, action, password, delete)
    else:
        if action == "encrypt":
            encrypt_file(path, password, delete)
        else:
            decrypt_file(path, password)

# ---------------- Main ----------------
def main():
    parser = argparse.ArgumentParser(description="Professional Secure File Crypto Tool")
    parser.add_argument("action", choices=["encrypt", "decrypt"], help="Action to perform")
    parser.add_argument("path", help="File or directory path")
    parser.add_argument("--password", help="Password (prompt if not provided)")
    parser.add_argument("--delete", action="store_true", help="Securely delete originals (encrypt only) - Use with caution!")
    args = parser.parse_args()

    banner()
    password = args.password or getpass("Enter password: ")
    is_dir = os.path.isdir(args.path)
    if is_dir:
        process_directory(args.path, args.action, password, args.delete)
    else:
        if args.action == "encrypt":
            encrypt_file(args.path, password, args.delete)
        elif args.action == "decrypt":
            if args.delete:
                print(Fore.YELLOW + "[!] Delete ignored for decryption.")
            decrypt_file(args.path, password)

if __name__ == "__main__":
    if len(os.sys.argv) > 1:
        main()
    else:
        interactive_mode()