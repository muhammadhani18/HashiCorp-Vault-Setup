Here is the complete guide in Markdown format. You can save this as `README.md` for your project documentation.

---

# HashiCorp Vault Local Setup Guide

This guide covers setting up an Administrator account, a restricted human user for specific secrets, and a machine user (AppRole) for Python applications using **KV Version 2** secrets.

## Prerequisites

* Vault is installed and unsealed.
* You are logged in as `root` (initially).
* Your secrets engine is enabled at `quest/`.

---

## 1. Create an Administrator (Human)

Instead of using the root token, create a persistent admin user.

### A. Enable Userpass Authentication

1. Go to **Access** > **Auth Methods**.
2. Click **Enable new method**.
3. Select **Username & Password** and click **Enable Method**.

### B. Create Admin Policy

1. Go to **Policies** > **Create ACL Policy**.
2. **Name:** `admin`
3. **Policy:**
```hcl
# Grant full control to all paths
path "*" {
  capabilities = ["create", "read", "update", "delete", "list", "sudo"]
}

```



### C. Create Admin User

1. Go to **Access** > **Auth Methods** > **userpass**.
2. Click **Create user**.
3. **Username:** `admin-user` (or your name).
4. **Password:** (Set your password).
5. **Generated Token's Policies:** Type `admin` and click **Add**.
6. Click **Save**.

---

## 2. Create a Restricted Writer (Human)

Create a user who can Create/Update secrets in `quest/` but **cannot Delete** them.

### A. Create Writer Policy

1. Go to **Policies** > **Create ACL Policy**.
2. **Name:** `quest-writer`
3. **Policy:**
```hcl
# Allow viewing the list of keys in UI
path "quest/metadata/*" {
  capabilities = ["list", "read"]
}

# Allow Create/Update/Read, but NOT Delete
path "quest/data/*" {
  capabilities = ["create", "update", "read"]
}

```



### B. Create Writer User

1. Go to **Access** > **Auth Methods** > **userpass**.
2. Click **Create user**.
3. **Username:** `quest-user`
4. **Generated Token's Policies:** Type `quest-writer` and click **Add**.
5. Click **Save**.

---

## 3. Create Machine Access (AppRole)

Create a "Service Account" for Python code that has **Read-Only** access to a specific secret.

### A. Create Read-Only Policy

1. Go to **Policies** > **Create ACL Policy**.
2. **Name:** `staging-read-only`
3. **Policy:**
```hcl
# Strict read-only for one specific secret path
path "quest/data/secure-vision-staging" {
  capabilities = ["read"]
}

```



### B. Enable AppRole & Configure (Terminal)

These steps are best done via the terminal (or the Web CLI in the UI) to easily generate credentials.

1. **Enable AppRole Engine:**
```bash
vault auth enable approle

```


2. **Create the Role & Attach Policy:**
This command creates a role named `staging-bot` and attaches the policy created in Step A.
```bash
vault write auth/approle/role/staging-bot \
    token_policies="staging-read-only" \
    token_ttl=1h \
    token_max_ttl=4h

```



### C. Get Credentials for Code

You need these two values for your Python script.

1. **Get Role ID (Username):**
```bash
vault read auth/approle/role/staging-bot/role-id

```


2. **Get Secret ID (Password):**
```bash
vault write -f auth/approle/role/staging-bot/secret-id

```

---

## 4. **Policy for a user to access only a specific project in a secrets engine (Read Only)**
```hcl

path "<secrets_engine_name>/metadata" {
  capabilities = ["list"]
}

path "<secrets_engine_name>/metadata/<project_name>" {
  capabilities = ["read", "list"]
}

path "<secrets_engine_name>/data/<project_name>" {
  capabilities = ["read"]
}

path "<secrets_engine_name>/data/*" {
  capabilities = ["deny"]
}

```

---

## 5. Python Integration Code

Use the credentials from Step 3. Since this is a local setup with a self-signed certificate, SSL verification is disabled.

```python
import hvac
import sys
import urllib3

# Suppress "InsecureRequest" warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 1. Initialize Client (Verify=False for local self-signed certs)
client = hvac.Client(url='https://127.0.0.1:8200', verify=False)

# 2. Login
ROLE_ID = 'paste-role-id-here'
SECRET_ID = 'paste-secret-id-here'

try:
    client.auth.approle.login(role_id=ROLE_ID, secret_id=SECRET_ID)
except Exception as e:
    print(f"Auth Failed: {e}")
    sys.exit(1)

# 3. Read Secret
try:
    # Note: KVv2 requires mounting point and path separated
    read_response = client.secrets.kv.v2.read_secret_version(
        mount_point='quest',
        path='secure-vision-staging'
    )
    print(read_response['data']['data'])
except hvac.exceptions.Forbidden:
    print("Access Denied.")

```