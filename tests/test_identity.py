from network.identity import is_genuine, new_keypair, sign


def test_genuine_message_passes():
    private, public = new_keypair()
    message = b"hello"
    assert is_genuine(public, sign(private, message), message)


def test_impostor_is_rejected():
    _, a_public = new_keypair()
    b_private, _ = new_keypair()
    message = b"hello"
    assert not is_genuine(a_public, sign(b_private, message), message)


def test_altered_message_is_rejected():
    private, public = new_keypair()
    signature = sign(private, b"pay 10")
    assert not is_genuine(public, signature, b"pay 1000")
