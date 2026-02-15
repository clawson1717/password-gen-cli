# Password Generator CLI

A secure password and passphrase generator CLI tool written in Python. Uses Python's `secrets` module for cryptographically strong randomness.

## Features

- 🔐 **Secure Password Generation** - Uses Python's `secrets` module (CSPRNG)
- 📝 **Memorable Passphrases** - Diceware-style word-based passphrases
- 🎨 **Customizable** - Control length, character sets, and options
- 💪 **Strength Estimation** - Check password strength (weak, medium, strong, very strong)
- 👁️ **Ambiguous Character Exclusion** - Option to exclude confusing characters (0, O, l, 1, etc.)
- 📋 **Clipboard Support** - Copy generated passwords directly to clipboard
- 🌈 **Colored Output** - Easy-to-read terminal output

## Installation

```bash
git clone https://github.com/clawson1717/password-gen-cli.git
cd password-gen-cli
pip install -r requirements.txt
```

## Usage

### Generate a Password

```bash
# Generate a 16-character password with default settings
python src/password_gen.py password

# Generate a 20-character password with all character types
python src/password_gen.py password --length 20 --upper --lower --numbers --symbols

# Generate password excluding ambiguous characters
python src/password_gen.py password --length 16 --no-ambiguous

# Copy to clipboard
python src/password_gen.py password --copy
```

### Generate a Passphrase

```bash
# Generate a 6-word passphrase
python src/password_gen.py passphrase --words 6

# Generate with a custom word separator
python src/password_gen.py passphrase --words 5 --separator "-"

# Copy to clipboard
python src/password_gen.py passphrase --copy
```

### Check Password Strength

```bash
python src/password_gen.py check "MyPassword123!"
```

## Options

### Password Options
- `-l, --length` - Password length (default: 16)
- `-u, --upper` - Include uppercase letters (A-Z)
- `-L, --lower` - Include lowercase letters (a-z)
- `-n, --numbers` - Include numbers (0-9)
- `-s, --symbols` - Include symbols (!@#$%^&*...)
- `--no-ambiguous` - Exclude ambiguous characters (0, O, l, 1, I, |)
- `-c, --copy` - Copy to clipboard

### Passphrase Options
- `-w, --words` - Number of words (default: 6)
- `--separator` - Word separator (default: space)
- `-c, --copy` - Copy to clipboard

## Security

This tool uses Python's `secrets` module, which provides access to the most secure source of randomness available on your operating system (e.g., `/dev/urandom` on Unix-like systems, CryptGenRandom on Windows). This is suitable for cryptographic applications including password generation.

## License

MIT License
