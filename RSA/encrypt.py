import logging
import rsa


# Configure the root logger
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)


#Load the public_key
with open('RSA/public_key_file', 'rb') as public_key_file:
    public_key=public_key_file.read()

#Convert public key to desired formart
public_key=rsa.PublicKey.load_pkcs1(public_key)

#load AES key
with open('AES/key_file.txt', 'rb') as key_file:
    AES_KEY=key_file.read()


encrypted_AES_key=rsa.encrypt(message = AES_KEY, pub_key=public_key )

with open('RSA/encrypted_AES_key_file', 'wb') as encrypted_AES_key_file:
    encrypted_AES_key_file.write(encrypted_AES_key)




