# oci-certificates-managed-ca

A managed internal PKI on **OCI Certificates**: an internally generated root
certificate authority, a leaf certificate issued by that CA with bounded
validity, and an **Events rule** that notifies an ONS topic (email) when
certificates or the CA approach expiry. Plus a dependency-free Python auditor
that checks a CA/certificate configuration JSON against PKI guardrails.

## Deployment status (read this first)

Nothing in this repo has been applied to a live OCI tenancy. What has actually
run, in CI and locally:

- 19 Python unit + hygiene tests (`python -m unittest discover -s tests`)
- `terraform fmt -check -recursive`, `init -backend=false`, `validate`
- 6 offline `terraform test` runs against a mocked provider (no cloud calls)

The Python auditor runs offline against JSON documents. The bundled
`audit/sample_certificate_config.json` is a SIMULATED, hand-written sample,
clearly labeled as such. Real deployment waits on tenancy credentials and
explicit approval; see the bottom of this README.

## Architecture

```
Root CA (generated internally, SHA256_WITH_RSA)
        |  issues
        v
Leaf certificate (app.example.com, validity <= 397 days)
        |
Events rule (certificate / CA expiring) -> ONS topic -> email
```

| Module | Resources |
|---|---|
| `certificates` | root CA (internally generated) + leaf cert issued by it |
| `events` | ONS topic + email subscription + expiry event rule |

## Python tool: certificate auditor

`audit/certificate_auditor.py` validates a CA/certificate config document:
internally generated root CA, SHA-2 signing, common names present, leaf
validity within the 397-day CA/B Forum limit, and no private key material in
the document. Pure standard library, no OCI SDK.

```sh
python audit/certificate_auditor.py < audit/sample_certificate_config.json
```

## CI

GitHub Actions (`.github/workflows/ci.yml`) runs the Python test matrix
(3.10-3.12) and the Terraform gates above. Everything runs with no cloud
credentials.

## Real deployment path (not done yet)

1. Fill `terraform/environments/dev/terraform.tfvars` from `.example` (never commit it).
2. `terraform -chdir=terraform/environments/dev init && apply` with your own tenancy.
3. Issue a test leaf and verify the chain with `openssl verify`.
4. Only after a verified `apply` may anyone claim this is deployed. No Oracle
   confidential code or customer data is used anywhere in this repo.
