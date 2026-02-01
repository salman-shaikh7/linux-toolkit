import logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

from cryptography.fernet import Fernet

key = Fernet.generate_key()

# write key to file
with open('key_file.txt', 'wb') as f:
    f.write(key)

logger.info("Key saved to key_file.txt")
