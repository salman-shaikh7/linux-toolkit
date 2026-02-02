import logging
import rsa

# Configure the root logger
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)


#Load the public_key
with open('RSA/private_key_file', 'rb') as private_key_file:
    private_key=private_key_file.read()

print(private_key)
#Convert public key to desired formart
private_key=rsa.PrivateKey.load_pkcs1(private_key)

#load AES key
with open('RSA/encrypted_AES_key_file', 'rb') as encrypted_AES_key_file:
    AES_KEY=encrypted_AES_key_file.read()

print(AES_KEY)

decrypted_AES_key=rsa.decrypt(crypto = AES_KEY, priv_key=private_key)

with open('RSA/decrypted_AES_key_file', 'wb') as decrypted_AES_key_file:
    decrypted_AES_key_file.write(decrypted_AES_key)