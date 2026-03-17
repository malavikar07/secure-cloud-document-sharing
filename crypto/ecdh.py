from cryptography.hazmat.primitives.asymmetric import ec

def generate_keys():
    private_key = ec.generate_private_key(ec.SECP256R1())
    public_key = private_key.public_key()
    return private_key, public_key

def generate_shared_key(private_key, peer_public_key):
    return private_key.exchange(ec.ECDH(), peer_public_key)