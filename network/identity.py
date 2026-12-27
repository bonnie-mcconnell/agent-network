from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.exceptions import InvalidSignature

private_a = Ed25519PrivateKey.generate()
public_a = private_a.public_key()

message = b"I am agent A"
signature = private_a.sign(message) # create signature

def is_genuine(public_key, signature, message):
    try:
        public_key.verify(signature, message)  # ask the public key to verify
        return True
    except InvalidSignature:
        return False

print(is_genuine(public_a, signature, message))

private_b = Ed25519PrivateKey.generate()
fake_signature = private_b.sign(message)

print(is_genuine(public_a, fake_signature, message))        # B posing as A
print(is_genuine(public_a, signature, b"I am agent B"))