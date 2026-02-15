#!/usr/bin/env python3
"""
Unit tests for the password generator CLI.
"""

import unittest
import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from password_gen import (
    generate_password,
    generate_passphrase,
    estimate_strength,
    UPPERCASE,
    LOWERCASE,
    NUMBERS,
    SYMBOLS,
    AMBIGUOUS
)


class TestPasswordGeneration(unittest.TestCase):
    """Test cases for password generation."""
    
    def test_default_password_length(self):
        """Test that default password has correct length."""
        password = generate_password()
        self.assertEqual(len(password), 16)
    
    def test_custom_password_length(self):
        """Test that custom password length works."""
        for length in [8, 12, 24, 32]:
            password = generate_password(length=length)
            self.assertEqual(len(password), length)
    
    def test_password_contains_uppercase(self):
        """Test that password can contain uppercase letters."""
        password = generate_password(length=50, use_upper=True, use_lower=False, 
                                     use_numbers=False, use_symbols=False)
        self.assertTrue(any(c in UPPERCASE for c in password))
        self.assertTrue(all(c in UPPERCASE for c in password))
    
    def test_password_contains_lowercase(self):
        """Test that password can contain lowercase letters."""
        password = generate_password(length=50, use_upper=False, use_lower=True,
                                     use_numbers=False, use_symbols=False)
        self.assertTrue(any(c in LOWERCASE for c in password))
        self.assertTrue(all(c in LOWERCASE for c in password))
    
    def test_password_contains_numbers(self):
        """Test that password can contain numbers."""
        password = generate_password(length=50, use_upper=False, use_lower=False,
                                     use_numbers=True, use_symbols=False)
        self.assertTrue(any(c in NUMBERS for c in password))
        self.assertTrue(all(c in NUMBERS for c in password))
    
    def test_password_contains_symbols(self):
        """Test that password can contain symbols."""
        password = generate_password(length=50, use_upper=False, use_lower=False,
                                     use_numbers=False, use_symbols=True)
        self.assertTrue(any(c in SYMBOLS for c in password))
        self.assertTrue(all(c in SYMBOLS for c in password))
    
    def test_password_excludes_ambiguous(self):
        """Test that ambiguous characters can be excluded."""
        # Generate many passwords to increase chance of hitting ambiguous chars
        for _ in range(100):
            password = generate_password(length=20, exclude_ambiguous=True)
            for char in AMBIGUOUS:
                self.assertNotIn(char, password)
    
    def test_password_no_character_set_error(self):
        """Test that error is raised when no character set is selected."""
        with self.assertRaises(ValueError):
            generate_password(use_upper=False, use_lower=False, 
                            use_numbers=False, use_symbols=False)


class TestPassphraseGeneration(unittest.TestCase):
    """Test cases for passphrase generation."""
    
    def test_default_passphrase_word_count(self):
        """Test that default passphrase has correct word count."""
        passphrase = generate_passphrase()
        words = passphrase.split()
        self.assertEqual(len(words), 6)
    
    def test_custom_passphrase_word_count(self):
        """Test that custom word count works."""
        for count in [4, 5, 8, 10]:
            passphrase = generate_passphrase(num_words=count)
            words = passphrase.split()
            self.assertEqual(len(words), count)
    
    def test_passphrase_custom_separator(self):
        """Test that custom separator works."""
        passphrase = generate_passphrase(num_words=5, separator="-")
        self.assertEqual(passphrase.count("-"), 4)
        self.assertNotIn(" ", passphrase)
    
    def test_passphrase_contains_only_lowercase(self):
        """Test that passphrase words are lowercase."""
        passphrase = generate_passphrase(num_words=10)
        self.assertEqual(passphrase.lower(), passphrase)
    
    def test_different_passphrases_generated(self):
        """Test that multiple passphrases are likely different."""
        passphrases = [generate_passphrase() for _ in range(10)]
        # All should be unique (very high probability)
        self.assertEqual(len(set(passphrases)), len(passphrases))


class TestStrengthEstimation(unittest.TestCase):
    """Test cases for password strength estimation."""
    
    def test_weak_password(self):
        """Test that short simple passwords are weak."""
        strength, _, score = estimate_strength("abc")
        self.assertEqual(strength, "WEAK")
        self.assertLessEqual(score, 2)
    
    def test_strong_password(self):
        """Test that complex passwords are strong."""
        strength, _, score = estimate_strength("MyStr0ng!Pass#2024")
        self.assertIn(strength, ["STRONG", "VERY STRONG"])
        self.assertGreater(score, 4)
    
    def test_very_strong_password(self):
        """Test that very long complex passwords are very strong."""
        strength, _, score = estimate_strength("MyV3ryStr0ng!P@ssw0rd#2024!Extra")
        self.assertEqual(strength, "VERY STRONG")
        self.assertGreater(score, 6)
    
    def test_length_contributes_to_strength(self):
        """Test that longer passwords get higher scores."""
        short_score = estimate_strength("Ab1!")[2]
        medium_score = estimate_strength("Abcdef1!Abc")[2]
        long_score = estimate_strength("Abcdef1!Abcdefgh1!")[2]
        
        self.assertLess(short_score, medium_score)
        self.assertLess(medium_score, long_score)
    
    def test_variety_contributes_to_strength(self):
        """Test that character variety contributes to strength."""
        lower_only = estimate_strength("abcdefghijklmnopqrstuvwxyz")[2]
        mixed = estimate_strength("Abcdefghijklmnopqrstuvwxyz1!")[2]
        
        self.assertLess(lower_only, mixed)


class TestSecurityProperties(unittest.TestCase):
    """Test security-related properties."""
    
    def test_passwords_are_different(self):
        """Test that generated passwords are likely different."""
        passwords = [generate_password() for _ in range(100)]
        self.assertEqual(len(set(passwords)), len(passwords))
    
    def test_passphrase_entropy(self):
        """Test that passphrases have reasonable entropy."""
        # More words = more entropy
        short_phrases = set(generate_passphrase(num_words=3) for _ in range(50))
        long_phrases = set(generate_passphrase(num_words=8) for _ in range(50))
        
        # Both should have high variety
        self.assertGreater(len(short_phrases), 45)
        self.assertGreater(len(long_phrases), 45)


if __name__ == "__main__":
    unittest.main()
