#!/usr/bin/env python3
"""
caesar.py
---------
Core logic for the Caesar Cipher algorithm.
Handles encryption, decryption, and input sanitization with strict
adherence to A-Z uppercase constraints while preserving punctuation.
"""

import string
from typing import List


class CaesarCipher:
    """
    A robust implementation of the Caesar Cipher.

    Attributes:
        ALPHABET (str): The standard uppercase English alphabet (A-Z).
    """

    ALPHABET = string.ascii_uppercase

    @staticmethod
    def validate_shift(shift: int) -> int:
        """
        Validates and normalizes the shift value.

        Args:
            shift (int): The raw shift value.

        Returns:
            int: A normalized shift value between 0 and 25.
        """
        # Python's modulo operator handles negative numbers correctly
        # (e.g., -1 % 26 -> 25), allowing for reverse shifting.
        return shift % 26

    @classmethod
    def encrypt(cls, plaintext: str, shift: int) -> str:
        """
        Encrypts the plaintext using the Caesar Cipher algorithm.

        Args:
            plaintext (str): The input text to encrypt.
            shift (int): The number of positions to shift right.

        Returns:
            str: The encrypted ciphertext (uppercase).
        """
        normalized_shift = cls.validate_shift(shift)
        sanitized_input = plaintext.upper()
        result: List[str] = []

        for char in sanitized_input:
            if char in cls.ALPHABET:
                # Find current index, add shift, wrap around with modulo
                original_index = cls.ALPHABET.index(char)
                new_index = (original_index + normalized_shift) % 26
                result.append(cls.ALPHABET[new_index])
            else:
                # Append punctuation/spaces/numbers as is
                result.append(char)

        return "".join(result)

    @classmethod
    def decrypt(cls, ciphertext: str, shift: int) -> str:
        """
        Decrypts the ciphertext using the Caesar Cipher algorithm.

        Args:
            ciphertext (str): The input text to decrypt.
            shift (int): The original shift value used for encryption.

        Returns:
            str: The decrypted plaintext.
        """
        # Decryption is simply encryption with the negative shift
        return cls.encrypt(ciphertext, -shift)

    @classmethod
    def get_shifted_alphabet(cls, shift: int) -> str:
        """
        Returns the full alphabet shifted by the given amount.
        Useful for rendering the visual cipher wheel or key reference.

        Args:
            shift (int): The shift value.

        Returns:
            str: A string representing A-Z shifted (e.g. shift 1 -> "BC...ZA")
        """
        normalized_shift = cls.validate_shift(shift)
        # Slicing: [shift:] takes end part, [:shift] takes start part
        return cls.ALPHABET[normalized_shift:] + cls.ALPHABET[:normalized_shift]


# Self-check block for quick testing
if __name__ == "__main__":
    TEST_TEXT = "HELLO, WORLD!"
    SHIFT_VAL = 3

    encrypted = CaesarCipher.encrypt(TEST_TEXT, SHIFT_VAL)
    decrypted = CaesarCipher.decrypt(encrypted, SHIFT_VAL)

    print(f"Original:  {TEST_TEXT}")
    print(f"Encrypted: {encrypted}")
    print(f"Decrypted: {decrypted}")
    print(f"Wheel +{SHIFT_VAL}:  {CaesarCipher.get_shifted_alphabet(SHIFT_VAL)}")