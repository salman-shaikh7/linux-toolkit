import logging
import base64

# Configure the root logger
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

# Encoding
text = "Hello World" 
bytes = text.encode('utf-8') # text to binary 
base64_encoded_bytes = base64.b64encode(bytes) # binary to base64 encoded


# Decoding
base64_decoded_bytes= base64.b64decode(base64_encoded_bytes)  # base64 to binary
text = base64_decoded_bytes.decode('utf-8')


# logging
logger.info('----------ENCODING-----------')
logger.info(f'text : {text}')
logger.info(f'bytes : {bytes}')
logger.info(f'base64_encoded_bytes : {base64_encoded_bytes}')

logger.info('----------DECODING-----------')
logger.info(f'base64_encoded_bytes : {base64_encoded_bytes}')
logger.info(f'base64_decoded_bytes : {base64_decoded_bytes}')
logger.info(f'text : {text}')
