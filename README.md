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

### Using Custom Wordlists

```bash
# Use a custom wordlist file
python src/password_gen.py passphrase --wordlist /path/to/my/wordlist.txt

# Save the default wordlist to a file (for reference or modification)
python src/password_gen.py passphrase --save-wordlist default_words.txt

# Generate passphrase with custom wordlist and save to clipboard
python src/password_gen.py passphrase --wordlist my_words.txt --words 8 --copy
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
- `--wordlist PATH` - Path to custom wordlist file (one word per line)
- `--save-wordlist PATH` - Save the default wordlist to a file and exit

### Wordlist Format

Custom wordlists must meet the following requirements:

- **File format**: Plain text file (UTF-8 encoding)
- **One word per line**: Each line contains a single word
- **Minimum size**: At least 100 unique words (for security)
- **Comments**: Lines starting with `#` are treated as comments and ignored
- **Duplicates**: Duplicate words are automatically removed
- **Case**: Words are converted to lowercase

#### Example Custom Wordlist

```bash
# Create a custom Spanish wordlist
cat > spanish_words.txt << 'EOF'
# Spanish Wordlist for Password Generation
# Minimum 100 words required

casa
perro
gato
árbol
libro
mesa
silla
puerta
ventana
coche
# ... add at least 90 more words ...
EOF

# Use the custom wordlist
python src/password_gen.py passphrase --wordlist spanish_words.txt --words 6
```

#### Creating a Wordlist from a Text File

```bash
# Extract words from a text file, clean them up, and create a wordlist
cat my_book.txt | \
  tr ' ' '\n' | \
  tr -d '[:punct:]' | \
  tr '[:upper:]' '[:lower:]' | \
  grep -E '^[a-z]{4,12}$' | \
  sort -u | \
  head -1000 > my_wordlist.txt

# Verify the wordlist has enough words
wc -l my_wordlist.txt

# Use your custom wordlist
python src/password_gen.py passphrase --wordlist my_wordlist.txt
```

## Security

This tool uses Python's `secrets` module, which provides access to the most secure source of randomness available on your operating system (e.g., `/dev/urandom` on Unix-like systems, CryptGenRandom on Windows). This is suitable for cryptographic applications including password generation.

## License

MIT License
