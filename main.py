import hvac
import sys
import urllib3 # Import this to suppress the warning messages
import os
from dotenv import load_dotenv

load_dotenv()

VAULT_ADDR = os.getenv('VAULT_ADDR')
VAULT_ROLE_ID = os.getenv('VAULT_ROLE_ID')
VAULT_SECRET_ID = os.getenv('VAULT_SECRET_ID')

# OPTIONAL: Disable the "InsecureRequestWarning" so your console stays clean
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 1. Initialize the Client
# FIX: Added 'verify=False' to skip SSL verification for local testing
client = hvac.Client(
    url=VAULT_ADDR, 
    verify=False 
)

# 2. Login using AppRole (The "Machine" way)
ROLE_ID = VAULT_ROLE_ID
SECRET_ID = VAULT_SECRET_ID

try:
    client.auth.approle.login(
        role_id=ROLE_ID,
        secret_id=SECRET_ID
    )
except Exception as e:
    print(f"Authentication failed: {e}")
    sys.exit(1)

# 3. Read the Secret
try:
    read_response = client.secrets.kv.v2.read_secret_version(
        mount_point='quest',
        path='secure-vision-staging'
    )

    # 4. Extract the actual data
    secret_data = read_response['data']['data']
    
    print("Success! Here are your secrets:")
    print(secret_data)

except hvac.exceptions.Forbidden:
    print("Access Denied! The policy is working correctly (or you lack permission).")
except Exception as e:
    print(f"An error occurred: {e}")