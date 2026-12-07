resource "oci_certificates_management_certificate_authority" "root" {
  compartment_id = var.compartment_ocid
  name           = "internal-root-ca"

  certificate_authority_config {
    config_type       = "ROOT_CA_GENERATED_INTERNALLY"
    signing_algorithm = "SHA256_WITH_RSA"

    subject {
      common_name         = var.ca_common_name
      organization        = "Example Internal PKI"
      organizational_unit = "Platform"
      country             = "IN"
    }
  }

  freeform_tags = {
    project = "oci-certificates-managed-ca"
  }
}

resource "oci_certificates_management_certificate" "leaf" {
  compartment_id = var.compartment_ocid
  name           = "app-leaf-cert"

  certificate_config {
    config_type                     = "ISSUED_BY_INTERNAL_CA"
    issuer_certificate_authority_id = oci_certificates_management_certificate_authority.root.id
    version_name                    = "v1"

    subject {
      common_name = var.leaf_common_name
    }

    validity {
      time_of_validity_not_after = var.leaf_validity_not_after
    }
  }

  freeform_tags = {
    project = "oci-certificates-managed-ca"
  }
}
