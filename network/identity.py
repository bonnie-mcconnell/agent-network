from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.exceptions import InvalidSignature


def new_keypair():
    private_key = Ed25519PrivateKey.generate()
    public_key = private_key.public_key()
    return (private_key, public_key)

def sign(private_key, message):
    return private_key.sign(message)

def is_genuine(public_key, signature, message):
    try:
        public_key.verify(signature, message)  # ask the public key to verify
        return True
    except InvalidSignature:
        return False