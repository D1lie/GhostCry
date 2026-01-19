# GhostCry – Secure File Encryption Toolkit

GhostCry is a Python-based file encryption toolkit designed for secure local data protection. It uses strong symmetric cryptography to encrypt and decrypt files and directories, with simple CLI workflows and clear separation between core and advanced use cases.

The project includes two tools:

* **GhostCry** – the core, lightweight encryption utility
* **GhostCry Sentinel** – an advanced version built for professional and organizational use

---

## Included Tools

### 1. GhostCry (Core)

**File:** `GhostCry.py`
**Purpose:** Simple and reliable file encryption and decryption

GhostCry Core is the foundation of the project. It is designed for individual use cases where quick, secure file encryption is needed without extra complexity.

**Features**

* Encrypt and decrypt individual files
* Uses strong Fernet symmetric encryption
* Simple menu-based CLI
* Lightweight and fast
* Ideal for personal or standalone use

**Usage**

```
python3 GhostCry.py
```

Options:

```
[1] Encrypt File
[2] Decrypt File
```

---

### 2. GhostCry Sentinel

**File:** `GhostCry-Sentinel.py`
**Purpose:** Advanced encryption for professional and organizational environments

GhostCry Sentinel extends the core functionality with support for directories and a more structured interface. It is intended for users who need stronger operational control and scalability.

**Features**

* Encrypt and decrypt files and directories
* Professional CLI interface
* Strong cryptography using Fernet
* Designed for organizational or enterprise-style workflows
* Clear warnings and safety prompts

**Usage**

```
python3 GhostCry-Sentinel.py
```

Options:

```
[1] Encrypt File/Dir
[2] Decrypt File/Dir
```

---

## Installation

1. Clone the repository:

```
git clone https://github.com/username/ghostcry.git
cd ghostcry
```

2. Install dependencies:

```
pip install cryptography colorama
```

---

## Security Notes

* Encryption keys are required for decryption. Losing the key means permanent data loss.
* Never share your encryption key.
* Use this tool only for legitimate data protection purposes.
* GhostCry does not include key recovery or backdoors by design.

---

## Disclaimer

This project is intended for **defensive security and data protection only**.
Use responsibly and only on files you own or are authorized to protect.

---# GhostCry
