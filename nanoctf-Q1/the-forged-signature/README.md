# The Forged Signature

NanoCTF cryptography challenge: exploit a secret-prefix SHA-256 MAC using a length-extension attack.

## Challenge

The service signs a request with the vulnerable construction:

`SHA256(secret || message)`

Retrieve the intercepted request from `GET /challenge`. The secret is 16–32 bytes long. Forge a valid signature for the original message with `&role=admin` appended.

The complete forged message must be submitted as Base64 to preserve the binary SHA-256 glue padding:

```http
POST /verify
Content-Type: application/json

{
  "forged_message_b64": "BASE64_OF_COMPLETE_FORGED_BYTES",
  "signature": "64_HEX_CHARACTERS"
}
```

A successful forgery returns the flag.

## Run locally

Requires Node.js 20 or newer.

```sh
SECRET_KEY="$(openssl rand -hex 24)" FLAG="nanoCTF{local_test_flag}" npm start
```

The service listens on port 10000 by default. Set `PORT` to override it.

## Routes

- `GET /` — challenge landing page
- `GET /challenge` — intercepted message and signature
- `POST /verify` — verify the forged message and return the flag
- `GET /health` — health check

## Deployment

The service is stateless and requires no database. Configure `SECRET_KEY` and `FLAG` as private Render environment variables. Never commit either value.
