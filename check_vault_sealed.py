import hvac
import logging
import urllib3
import os
from dotenv import load_dotenv

load_dotenv()

# Setup simple logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger()

# Disable SSL warnings for local self-signed certs
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# --- CONFIGURATION ---
VAULT_URL = os.getenv('VAULT_ADDR')

def check_if_sealed():
    try:
        # Initialize Client
        client = hvac.Client(url=VAULT_URL, verify=False)
        
        # Check if Vault is reachable
        if not client.sys.is_sealed():
            logger.info("Vault is already unsealed and active.")
        else:
            logger.warning("Vault is SEALED.")

    except Exception as e:
        logger.error(f"Error connecting to Vault: {e}")
        return False

if __name__ == "__main__":
    check_if_sealed()