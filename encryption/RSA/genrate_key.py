import logging
import rsa


# Configure the root logger
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)


def genrate_key():

    (public_key, private_key) = rsa.newkeys(nbits=2048, accurate= True, poolsize=4, exponent= 65537)

    logger.info(f'public_key : {public_key}')

    logger.info(f'private_key : {private_key}')

    logger.info(f'private_key_PEM : {public_key.save_pkcs1('PEM')}')

    with open('public_key_file', 'wb') as public_key_file:
        public_key_file.write(public_key.save_pkcs1('PEM')) # convert binary to base64 along with start and end logo

    with open('private_key_file', 'wb') as private_key_file:
        private_key_file.write(private_key.save_pkcs1('PEM'))


if __name__ == "__main__":
    genrate_key()







