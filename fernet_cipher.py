import logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

from cryptography.fernet import Fernet

with open('key_file.txt', 'rb') as key_file:
    key = key_file.read()

logger.info(f'key : {key}')

cipher = Fernet(key=key)

input_text = 'Salman'

encrypted_text = cipher.encrypt(input_text.encode('UTF-8'))

logging.info(f'encrypted_text : {encrypted_text}')

decrypted_text = cipher.decrypt(encrypted_text)

logging.info(decrypted_text)







