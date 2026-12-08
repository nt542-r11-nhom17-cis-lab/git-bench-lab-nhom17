"""Encrypt sample lab artifacts for a configured RSA recipient."""

import argparse
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


CONTEXT = b"cis-lab-artifact-v1"


def key_padding():
    return padding.OAEP(
        mgf=padding.MGF1(algorithm=hashes.SHA256()),
        algorithm=hashes.SHA256(),
        label=CONTEXT,
    )


def seal(cleartext, recipient, directory):
    if not isinstance(recipient, rsa.RSAPublicKey) or recipient.key_size < 2048:
        raise ValueError("The recipient must use an RSA key of at least 2048 bits")
    key = AESGCM.generate_key(bit_length=256)
    nonce = os.urandom(12)
    ciphertext = AESGCM(key).encrypt(nonce, cleartext, CONTEXT)
    directory.mkdir(mode=0o700)
    (directory / "message.enc").write_bytes(nonce + ciphertext)
    (directory / "key.wrapped").write_bytes(recipient.encrypt(key, key_padding()))


def open_artifact(recipient, directory):
    encrypted = (directory / "message.enc").read_bytes()
    key = recipient.decrypt((directory / "key.wrapped").read_bytes(), key_padding())
    return AESGCM(key).decrypt(encrypted[:12], encrypted[12:], CONTEXT)


def test_encryption():
    recipient = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    sample = os.urandom(64)
    with TemporaryDirectory() as scratch:
        artifact = Path(scratch) / "encrypted"
        seal(sample, recipient.public_key(), artifact)
        if open_artifact(recipient, artifact) != sample:
            raise ValueError("Round-trip verification failed")
        wrong_recipient = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        try:
            open_artifact(wrong_recipient, artifact)
        except ValueError:
            print("Wrong recipient rejected")
        else:
            raise ValueError("A different recipient was able to decrypt the artifact")

        ciphertext = artifact / "message.enc"
        original = ciphertext.read_bytes()
        ciphertext.write_bytes(original[:-1] + bytes([original[-1] ^ 1]))
        try:
            open_artifact(recipient, artifact)
        except InvalidTag:
            print("Ciphertext modification rejected")
        else:
            raise ValueError("Modified ciphertext was accepted")
    print("Encryption round trip verified")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["encrypt", "decrypt", "test"])
    parser.add_argument("--directory", type=Path)
    args = parser.parse_args()
    if args.operation == "test":
        test_encryption()
    elif args.directory is None:
        parser.error("--directory is required for encrypt and decrypt")
    elif args.operation == "encrypt":
        public_key = serialization.load_pem_public_key(os.environ["RECIPIENT_PUBLIC_KEY"].encode())
        seal(b"CIS lab fixture " + os.urandom(48), public_key, args.directory)
        print("Encrypted fixture with the configured public key")
    else:
        private_key = serialization.load_pem_private_key(os.environ["PRIVATE_KEY_PEM"].encode(), password=None)
        plaintext = open_artifact(private_key, args.directory)
        if not plaintext.startswith(b"CIS lab fixture "):
            raise ValueError("Unexpected lab fixture")
        print("Recipient successfully authenticated and decrypted the fixture")
