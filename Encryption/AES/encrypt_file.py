import logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

from cryptography.fernet import Fernet

with open('key_file.txt') as key_file:
    key=key_file.read()

cipher = Fernet(key=key)

with open('input_file.json','rb') as input_file:
    input_data=input_file.read()

encrypted_data=cipher.encrypt(input_data)

with open('encrypted_file','wb') as encrypted_file:
    encrypted_file.write(encrypted_data)

logger.info(f'Encrypted file is stored in encrypted_file.txt')
