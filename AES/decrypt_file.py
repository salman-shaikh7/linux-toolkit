import logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

from cryptography.fernet import Fernet

with open('key_file.txt') as key_file:
    key=key_file.read()

cipher = Fernet(key=key)

with open('encrypted_file','rb') as encrypted_file:
    encrypted_data = encrypted_file.read()

decrypted_data = cipher.decrypt(encrypted_data)

with open('decrypted_file.json','wb') as decrypted_file:
    decrypted_file.write(decrypted_data)




