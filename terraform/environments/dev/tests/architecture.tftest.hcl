mock_provider "oci" {}

variables {
  region                  = "ap-mumbai-1"
  tenancy_ocid            = "ocid1.tenancy.oc1..tftest"
  compartment_ocid        = "ocid1.compartment.oc1..tftest"
  alarm_email             = "tftest@example.com"
  ca_common_name          = "tftest Internal Root CA"
  leaf_common_name        = "app.example.com"
  leaf_validity_not_after = "2027-01-01T00:00:00Z"
}

run "root_ca_internal" {
  command = plan
  assert {
    condition     = module.certificates.test_surface.ca_config_type == "ROOT_CA_GENERATED_INTERNALLY"
    error_message = "CA must be an internally generated root"
  }
}

run "strong_signing" {
  command = plan
  assert {
    condition     = can(regex("SHA(256|384|512)", module.certificates.test_surface.ca_signing))
    error_message = "CA signing algorithm must be SHA-2 family"
  }
}

run "ca_has_common_name" {
  command = plan
  assert {
    condition     = module.certificates.test_surface.ca_cn == var.ca_common_name
    error_message = "CA subject must carry the configured common name"
  }
}

run "leaf_issued_by_ca" {
  command = plan
  assert {
    condition     = module.certificates.test_surface.leaf_config_type == "ISSUED_BY_INTERNAL_CA"
    error_message = "leaf must be issued by the managed CA"
  }
  assert {
    condition     = module.certificates.test_surface.leaf_not_after == var.leaf_validity_not_after
    error_message = "leaf validity must match the configured not-after date"
  }
}

run "expiry_rule_enabled" {
  command = plan
  assert {
    condition     = module.events.test_surface.rule_enabled && module.events.test_surface.action_is_ons
    error_message = "expiry event rule must be enabled with an ONS action"
  }
}

run "expiry_rule_dest_topic" {
  command = apply
  assert {
    condition     = module.events.test_surface.dest_is_topic
    error_message = "expiry rule must deliver to the alerts topic"
  }
}
