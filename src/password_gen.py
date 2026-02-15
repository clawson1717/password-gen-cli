#!/usr/bin/env python3
"""
Password Generator CLI

A secure password and passphrase generator using Python's secrets module
for cryptographically strong randomness.
"""

import argparse
import os
import secrets
import string
import sys
from typing import List, Tuple

try:
    import colorama
    from colorama import Fore, Style
    colorama.init()
    HAS_COLOR = True
except ImportError:
    HAS_COLOR = False
    # Dummy classes for when colorama is not available
    class DummyColor:
        def __getattr__(self, name):
            return ''
    Fore = DummyColor()
    Style = DummyColor()

try:
    import pyperclip
    HAS_CLIPBOARD = True
except ImportError:
    HAS_CLIPBOARD = False

# Diceware-style word list (EFF short list - 1296 common words)
# This is a subset for demonstration - in production, use the full EFF wordlist
WORD_LIST = [
    "alpha", "bravo", "charlie", "delta", "echo", "foxtrot", "golf", "hotel",
    "india", "juliet", "kilo", "lima", "mike", "november", "oscar", "papa",
    "quebec", "romeo", "sierra", "tango", "uniform", "victor", "whiskey", "xray",
    "yankee", "zulu", "apple", "banana", "cherry", "date", "elderberry", "fig",
    "grape", "honeydew", "kiwi", "lemon", "mango", "nectarine", "orange", "peach",
    "quince", "raspberry", "strawberry", "tangerine", "ugli", "vanilla", "watermelon",
    "apricot", "blueberry", "cantaloupe", "dragonfruit", "acorn", "birch", "cedar",
    "douglas", "elm", "fir", "grove", "hickory", "iris", "juniper", "kudzu",
    "larch", "maple", "nettle", "oak", "pine", "quince", "rose", "spruce",
    "thistle", "violet", "willow", "yew", "zinnia", "amber", "bronze", "copper",
    "gold", "iron", "jade", "lead", "marble", "nickel", "obsidian", "pearl",
    "quartz", "ruby", "silver", "topaz", "uranium", "vanadium", "zinc", "crystal",
    "azure", "black", "crimson", "emerald", "fuchsia", "green", "indigo", "khaki",
    "lavender", "magenta", "navy", "olive", "purple", "red", "silver", "teal",
    "violet", "white", "yellow", "anchor", "boulder", "canyon", "dune", "fjord",
    "glacier", "harbor", "island", "jungle", "knoll", "lagoon", "meadow", "oasis",
    "peak", "reef", "savanna", "tundra", "valley", "waterfall", "zenith", "arch",
    "bridge", "castle", "dome", "estate", "fort", "gate", "hall", "igloo",
    "jail", "keep", "lodge", "manor", "nest", "palace", "quarter", "roof",
    "spire", "tower", "union", "villa", "wall", "yard", "abbey", "basin",
    "cave", "den", "eden", "forum", "garden", "haven", "inlet", "jetty",
    "key", "lake", "marsh", "north", "ocean", "pond", "river", "sea",
    "tide", "under", "vista", "wave", "axis", "band", "core", "disk",
    "edge", "face", "grid", "hub", "icon", "join", "knot", "link",
    "mesh", "node", "orbit", "path", "ring", "star", "track", "unit",
    "vector", "web", "bolt", "crown", "dart", "ember", "flame", "glow",
    "heat", "ignite", "jolt", "kindle", "light", "melt", "nova", "pulse",
    "quark", "radiant", "spark", "torch", "ultra", "volt", "warm", "xray",
    "beam", "ray", "shade", "beam", "pulse", "wave", "sonic", "lunar",
    "solar", "stellar", "cosmic", "galactic", "atomic", "quantum", "neural", "digital"
]

def load_wordlist(filepath: str, min_words: int = 100) -> List[str]:
    """
    Load a custom wordlist from a file.
    
    Args:
        filepath: Path to the wordlist file
        min_words: Minimum number of words required (default: 100)
    
    Returns:
        List of words loaded from the file
    
    Raises:
        FileNotFoundError: If the file doesn't exist
        PermissionError: If the file is not readable
        ValueError: If the wordlist has fewer than min_words words
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Wordlist file not found: {filepath}")
    
    if not os.path.isfile(filepath):
        raise ValueError(f"Wordlist path is not a file: {filepath}")
    
    if not os.access(filepath, os.R_OK):
        raise PermissionError(f"Wordlist file is not readable: {filepath}")
    
    words = []
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            for line in f:
                word = line.strip()
                # Skip empty lines and comments (lines starting with #)
                if word and not word.startswith('#'):
                    words.append(word.lower())
    except UnicodeDecodeError:
        raise ValueError(f"Wordlist file must be valid UTF-8 text: {filepath}")
    
    # Remove duplicates while preserving order
    seen = set()
    unique_words = []
    for word in words:
        if word not in seen:
            seen.add(word)
            unique_words.append(word)
    words = unique_words
    
    if len(words) < min_words:
        raise ValueError(
            f"Wordlist must contain at least {min_words} unique words, "
            f"but only found {len(words)}"
        )
    
    return words


def save_default_wordlist(filepath: str) -> int:
    """
    Save the default wordlist to a file.
    
    Args:
        filepath: Path where to save the wordlist
    
    Returns:
        Number of words written
    
    Raises:
        PermissionError: If unable to write to the file
    """
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("# Password Generator CLI - Default Wordlist\n")
            f.write("# One word per line. Lines starting with # are comments.\n")
            f.write("# This wordlist contains {} words.\n".format(len(WORD_LIST)))
            f.write("#\n")
            for word in WORD_LIST:
                f.write(f"{word}\n")
        return len(WORD_LIST)
    except (IOError, OSError) as e:
        raise PermissionError(f"Unable to write wordlist to {filepath}: {e}")


# Character sets
UPPERCASE = string.ascii_uppercase
LOWERCASE = string.ascii_lowercase
NUMBERS = string.digits
SYMBOLS = "!@#$%^&*()_+-=[]{}|;:,.<>?"

# Ambiguous characters that look similar
AMBIGUOUS = "0O1lI|"


def generate_password(
    length: int = 16,
    use_upper: bool = True,
    use_lower: bool = True,
    use_numbers: bool = True,
    use_symbols: bool = True,
    exclude_ambiguous: bool = False
) -> str:
    """Generate a secure random password."""
    # Build character set
    chars = ""
    if use_lower:
        chars += LOWERCASE
    if use_upper:
        chars += UPPERCASE
    if use_numbers:
        chars += NUMBERS
    if use_symbols:
        chars += SYMBOLS
    
    if not chars:
        raise ValueError("At least one character set must be enabled")
    
    # Remove ambiguous characters if requested
    if exclude_ambiguous:
        chars = ''.join(c for c in chars if c not in AMBIGUOUS)
    
    # Generate password using secrets for cryptographically secure randomness
    password = ''.join(secrets.choice(chars) for _ in range(length))
    return password


def generate_passphrase(num_words: int = 6, separator: str = " ", wordlist: List[str] = None) -> str:
    """Generate a Diceware-style passphrase."""
    words_source = wordlist if wordlist is not None else WORD_LIST
    words = [secrets.choice(words_source) for _ in range(num_words)]
    return separator.join(words)


def estimate_strength(password: str) -> Tuple[str, str, int]:
    """
    Estimate password strength.
    Returns: (strength_label, color, score)
    """
    score = 0
    length = len(password)
    
    # Length scoring
    if length >= 8:
        score += 1
    if length >= 12:
        score += 1
    if length >= 16:
        score += 1
    if length >= 20:
        score += 1
    
    # Character variety scoring
    has_lower = any(c in LOWERCASE for c in password)
    has_upper = any(c in UPPERCASE for c in password)
    has_number = any(c in NUMBERS for c in password)
    has_symbol = any(c in SYMBOLS for c in password)
    
    variety_count = sum([has_lower, has_upper, has_number, has_symbol])
    score += variety_count
    
    # Determine strength label
    if score <= 2:
        return "WEAK", Fore.RED, score
    elif score <= 4:
        return "MEDIUM", Fore.YELLOW, score
    elif score <= 6:
        return "STRONG", Fore.GREEN, score
    else:
        return "VERY STRONG", Fore.CYAN, score


def copy_to_clipboard(text: str) -> bool:
    """Copy text to clipboard if available."""
    if HAS_CLIPBOARD:
        try:
            pyperclip.copy(text)
            return True
        except Exception:
            return False
    return False


def print_password(password: str, strength_label: str = None, strength_color: str = ""):
    """Print password with optional strength indicator."""
    print(f"\n{Fore.CYAN}Generated Password:{Style.RESET_ALL}")
    print(f"{Fore.WHITE}{password}{Style.RESET_ALL}")
    if strength_label:
        print(f"Strength: {strength_color}{strength_label}{Style.RESET_ALL}")


def cmd_password(args):
    """Handle password generation command."""
    try:
        password = generate_password(
            length=args.length,
            use_upper=args.upper,
            use_lower=args.lower,
            use_numbers=args.numbers,
            use_symbols=args.symbols,
            exclude_ambiguous=args.no_ambiguous
        )
        
        strength_label, strength_color, _ = estimate_strength(password)
        print_password(password, strength_label, strength_color)
        
        if args.copy:
            if copy_to_clipboard(password):
                print(f"{Fore.GREEN}✓ Copied to clipboard{Style.RESET_ALL}")
            else:
                print(f"{Fore.YELLOW}⚠ Could not copy to clipboard{Style.RESET_ALL}")
        
        # Print character set info
        sets_used = []
        if args.lower:
            sets_used.append("lowercase")
        if args.upper:
            sets_used.append("uppercase")
        if args.numbers:
            sets_used.append("numbers")
        if args.symbols:
            sets_used.append("symbols")
        
        print(f"\nCharacter sets: {', '.join(sets_used) if sets_used else 'default'}")
        if args.no_ambiguous:
            print(f"Excluded ambiguous characters: {AMBIGUOUS}")
            
    except ValueError as e:
        print(f"{Fore.RED}Error: {e}{Style.RESET_ALL}", file=sys.stderr)
        sys.exit(1)


def cmd_passphrase(args):
    """Handle passphrase generation command."""
    # Handle --save-wordlist option first
    if args.save_wordlist:
        try:
            count = save_default_wordlist(args.save_wordlist)
            print(f"{Fore.GREEN}✓ Default wordlist saved to: {args.save_wordlist}{Style.RESET_ALL}")
            print(f"  Words written: {count}")
            return
        except PermissionError as e:
            print(f"{Fore.RED}Error: {e}{Style.RESET_ALL}", file=sys.stderr)
            sys.exit(1)
    
    # Load custom wordlist if specified
    wordlist = None
    if args.wordlist:
        try:
            wordlist = load_wordlist(args.wordlist)
            print(f"{Fore.GREEN}✓ Loaded {len(wordlist)} words from custom wordlist{Style.RESET_ALL}")
        except (FileNotFoundError, PermissionError, ValueError) as e:
            print(f"{Fore.RED}Error: {e}{Style.RESET_ALL}", file=sys.stderr)
            sys.exit(1)
    
    passphrase = generate_passphrase(
        num_words=args.words,
        separator=args.separator,
        wordlist=wordlist
    )
    
    print(f"\n{Fore.CYAN}Generated Passphrase:{Style.RESET_ALL}")
    print(f"{Fore.WHITE}{passphrase}{Style.RESET_ALL}")
    
    # Estimate strength (rough estimation based on word count)
    # Calculate bits per word based on wordlist size
    words_source = wordlist if wordlist is not None else WORD_LIST
    bits_per_word = (len(words_source) - 1).bit_length()
    entropy = args.words * bits_per_word
    
    if entropy < 40:
        strength = ("WEAK", Fore.RED)
    elif entropy < 60:
        strength = ("MEDIUM", Fore.YELLOW)
    elif entropy < 80:
        strength = ("STRONG", Fore.GREEN)
    else:
        strength = ("VERY STRONG", Fore.CYAN)
    
    print(f"Strength: {strength[1]}{strength[0]}{Style.RESET_ALL}")
    print(f"Estimated entropy: ~{entropy:.1f} bits ({bits_per_word} bits/word × {args.words} words)")
    
    if args.copy:
        if copy_to_clipboard(passphrase):
            print(f"{Fore.GREEN}✓ Copied to clipboard{Style.RESET_ALL}")
        else:
            print(f"{Fore.YELLOW}⚠ Could not copy to clipboard{Style.RESET_ALL}")


def cmd_check(args):
    """Handle password strength checking command."""
    password = args.password
    strength_label, strength_color, score = estimate_strength(password)
    
    print(f"\n{Fore.CYAN}Password Analysis:{Style.RESET_ALL}")
    print(f"Password: {Fore.WHITE}{password}{Style.RESET_ALL}")
    print(f"Length: {len(password)} characters")
    print(f"Strength: {strength_color}{strength_label}{Style.RESET_ALL} (score: {score}/8)")
    
    # Detailed analysis
    has_lower = any(c in LOWERCASE for c in password)
    has_upper = any(c in UPPERCASE for c in password)
    has_number = any(c in NUMBERS for c in password)
    has_symbol = any(c in SYMBOLS for c in password)
    
    print(f"\n{Fore.CYAN}Character Analysis:{Style.RESET_ALL}")
    print(f"  Lowercase letters: {'✓' if has_lower else '✗'}")
    print(f"  Uppercase letters: {'✓' if has_upper else '✗'}")
    print(f"  Numbers: {'✓' if has_number else '✗'}")
    print(f"  Symbols: {'✓' if has_symbol else '✗'}")
    
    # Recommendations
    print(f"\n{Fore.CYAN}Recommendations:{Style.RESET_ALL}")
    if len(password) < 12:
        print(f"  {Fore.YELLOW}• Consider using at least 12 characters{Style.RESET_ALL}")
    if not has_lower:
        print(f"  {Fore.YELLOW}• Add lowercase letters{Style.RESET_ALL}")
    if not has_upper:
        print(f"  {Fore.YELLOW}• Add uppercase letters{Style.RESET_ALL}")
    if not has_number:
        print(f"  {Fore.YELLOW}• Add numbers{Style.RESET_ALL}")
    if not has_symbol:
        print(f"  {Fore.YELLOW}• Add symbols for extra strength{Style.RESET_ALL}")
    if score >= 7:
        print(f"  {Fore.GREEN}• This is a strong password!{Style.RESET_ALL}")


def main():
    parser = argparse.ArgumentParser(
        description="Secure Password and Passphrase Generator CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s password --length 20 --copy
  %(prog)s password --no-ambiguous -u -L -n -s
  %(prog)s passphrase --words 6 --separator "-"
  %(prog)s check "MyPassword123!"
        """
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Commands")
    
    # Password command
    pass_parser = subparsers.add_parser("password", help="Generate a random password")
    pass_parser.add_argument("-l", "--length", type=int, default=16,
                            help="Password length (default: 16)")
    pass_parser.add_argument("-u", "--upper", action="store_true", default=True,
                            help="Include uppercase letters (default: True)")
    pass_parser.add_argument("-L", "--lower", action="store_true", default=True,
                            help="Include lowercase letters (default: True)")
    pass_parser.add_argument("-n", "--numbers", action="store_true", default=True,
                            help="Include numbers (default: True)")
    pass_parser.add_argument("-s", "--symbols", action="store_true", default=True,
                            help="Include symbols (default: True)")
    pass_parser.add_argument("--no-ambiguous", action="store_true",
                            help="Exclude ambiguous characters (0, O, l, 1, I, |)")
    pass_parser.add_argument("-c", "--copy", action="store_true",
                            help="Copy to clipboard")
    
    # Passphrase command
    phrase_parser = subparsers.add_parser("passphrase", help="Generate a memorable passphrase")
    phrase_parser.add_argument("-w", "--words", type=int, default=6,
                              help="Number of words (default: 6)")
    phrase_parser.add_argument("--separator", type=str, default=" ",
                              help="Word separator (default: space)")
    phrase_parser.add_argument("-c", "--copy", action="store_true",
                              help="Copy to clipboard")
    phrase_parser.add_argument("--wordlist", type=str, metavar="PATH",
                              help="Path to custom wordlist file (one word per line)")
    phrase_parser.add_argument("--save-wordlist", type=str, metavar="PATH",
                              help="Save the default wordlist to a file and exit")
    
    # Check command
    check_parser = subparsers.add_parser("check", help="Check password strength")
    check_parser.add_argument("password", help="Password to check")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    if args.command == "password":
        cmd_password(args)
    elif args.command == "passphrase":
        cmd_passphrase(args)
    elif args.command == "check":
        cmd_check(args)


if __name__ == "__main__":
    main()
