import json
import unittest

from audit import certificate_auditor as auditor

GOOD = {
    "ca": {
        "config_type": "ROOT_CA_GENERATED_INTERNALLY",
        "signing_algorithm": "SHA256_WITH_RSA",
        "subject": {"common_name": "Example Internal Root CA"},
        "validity_years": 10,
    },
    "leaf": {
        "config_type": "ISSUED_BY_INTERNAL_CA",
        "subject": {"common_name": "app.example.com"},
        "validity_days": 365,
        "issuer": "root",
    },
}


def good():
    return json.loads(json.dumps(GOOD))


class TestHandle(unittest.TestCase):
    def test_invalid_json(self):
        self.assertEqual(auditor.handle("{nope")["error"], "invalid JSON")

    def test_non_object(self):
        self.assertEqual(auditor.handle("[1]")["error"], "config must be a JSON object")

    def test_good_passes(self):
        out = auditor.handle(json.dumps(GOOD))
        self.assertTrue(out["ok"])
        self.assertEqual(out["verdict"], "pass")
        self.assertEqual(out["findings"], [])


class TestCa(unittest.TestCase):
    def test_bad_ca_type(self):
        c = good()
        c["ca"]["config_type"] = "ROOT_CA_IMPORTED_EXTERNALLY"
        self.assertTrue(any("config_type" in f for f in auditor.audit_config(c)))

    def test_weak_signing(self):
        c = good()
        c["ca"]["signing_algorithm"] = "SHA1_WITH_RSA"
        self.assertTrue(any("signing_algorithm" in f for f in auditor.audit_config(c)))

    def test_missing_ca_cn(self):
        c = good()
        c["ca"]["subject"] = {}
        self.assertTrue(any("common_name" in f for f in auditor.audit_config(c)))

    def test_ca_validity_bounds(self):
        c = good()
        c["ca"]["validity_years"] = 40
        self.assertTrue(any("validity_years" in f for f in auditor.audit_config(c)))


class TestLeaf(unittest.TestCase):
    def test_imported_leaf_rejected(self):
        c = good()
        c["leaf"]["config_type"] = "IMPORTED"
        self.assertTrue(any("ISSUED_BY_INTERNAL_CA" in f for f in auditor.audit_config(c)))

    def test_missing_issuer(self):
        c = good()
        del c["leaf"]["issuer"]
        self.assertTrue(any("issuing CA" in f for f in auditor.audit_config(c)))

    def test_leaf_validity_over_limit(self):
        c = good()
        c["leaf"]["validity_days"] = 825
        self.assertTrue(any("397" in f for f in auditor.audit_config(c)))

    def test_private_key_in_config(self):
        c = good()
        c["leaf"]["private_key_pem"] = "-----BEGIN RSA PRIVATE KEY-----\nMIIB..."
        self.assertTrue(any("private_key_pem" in f for f in auditor.audit_config(c)))


if __name__ == "__main__":
    unittest.main()
