"""Managed CA / certificate configuration auditor (dependency-free).

Checks a CA-and-certificate configuration document (JSON) against PKI
guardrails: internally generated root CA, strong signing algorithm, bounded
leaf validity (397 days max, CA/B Forum), common names present, and no
private key material in the document. Runs offline; input shape:

  {"ca": {"config_type": "ROOT_CA_GENERATED_INTERNALLY",
          "signing_algorithm": "SHA256_WITH_RSA",
          "subject": {"common_name": "Example Internal Root CA"},
          "validity_years": 10},
   "leaf": {"config_type": "ISSUED_BY_INTERNAL_CA",
            "subject": {"common_name": "app.example.com"},
            "validity_days": 365,
            "issuer": "root"}}

NOTE: this tool does not call OCI. The bundled sample is simulated,
hand-written data, clearly labeled.
"""

import json
import sys

VALID_CA_TYPE = ("ROOT_CA_GENERATED_INTERNALLY", "SUBORDINATE_CA_GENERATED_INTERNALLY")
VALID_SIGNING = ("SHA256_WITH_RSA", "SHA384_WITH_RSA", "SHA512_WITH_RSA",
                 "SHA256_WITH_ECDSA", "SHA384_WITH_ECDSA", "SHA512_WITH_ECDSA",
                 "SHA256_WITH_RSA_PSS", "SHA384_WITH_RSA_PSS", "SHA512_WITH_RSA_PSS")
MAX_LEAF_DAYS = 397
MAX_CA_YEARS = 25


def validate_ca(ca):
    """Return problems with the CA block."""
    if not isinstance(ca, dict):
        return ["ca must be a JSON object"]
    problems = []
    if ca.get("config_type") not in VALID_CA_TYPE:
        problems.append("ca config_type must be one of %s" % (VALID_CA_TYPE,))
    if ca.get("signing_algorithm") not in VALID_SIGNING:
        problems.append("ca signing_algorithm must be one of %s" % (VALID_SIGNING,))
    subject = ca.get("subject")
    if not isinstance(subject, dict) or not str(subject.get("common_name", "")).strip():
        problems.append("ca subject.common_name is required")
    years = ca.get("validity_years")
    if isinstance(years, bool) or not isinstance(years, (int, float)) or years < 1 or years > MAX_CA_YEARS:
        problems.append("ca validity_years must be 1-%d" % MAX_CA_YEARS)
    return problems


def validate_leaf(leaf):
    """Return problems with the leaf certificate block."""
    if not isinstance(leaf, dict):
        return ["leaf must be a JSON object"]
    problems = []
    if leaf.get("config_type") != "ISSUED_BY_INTERNAL_CA":
        problems.append("leaf config_type must be ISSUED_BY_INTERNAL_CA for a managed CA")
    if not leaf.get("issuer"):
        problems.append("leaf must name its issuing CA")
    subject = leaf.get("subject")
    if not isinstance(subject, dict) or not str(subject.get("common_name", "")).strip():
        problems.append("leaf subject.common_name is required")
    days = leaf.get("validity_days")
    if isinstance(days, bool) or not isinstance(days, (int, float)) or days < 1:
        problems.append("leaf validity_days must be a positive number")
    elif days > MAX_LEAF_DAYS:
        problems.append("leaf validity_days must be %d or fewer (CA/B Forum limit)" % MAX_LEAF_DAYS)
    if leaf.get("private_key_pem"):
        problems.append("leaf must not carry private_key_pem in the config; OCI generates and stores it")
    return problems


def audit_config(cfg):
    """Audit a parsed config document and return a list of findings."""
    findings = []
    findings.extend(validate_ca(cfg.get("ca", {})))
    findings.extend(validate_leaf(cfg.get("leaf", {})))
    return findings


def handle(raw):
    """Entry point: raw JSON config -> result dict."""
    try:
        cfg = json.loads(raw)
    except (TypeError, ValueError):
        return {"ok": False, "error": "invalid JSON"}
    if not isinstance(cfg, dict):
        return {"ok": False, "error": "config must be a JSON object"}
    findings = audit_config(cfg)
    return {
        "ok": True,
        "verdict": "pass" if not findings else "fail",
        "findings": findings,
    }


if __name__ == "__main__":
    data = sys.stdin.read()
    print(json.dumps(handle(data), indent=2, sort_keys=True))
