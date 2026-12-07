output "ca_id" {
  value = oci_certificates_management_certificate_authority.root.id
}

output "certificate_id" {
  value = oci_certificates_management_certificate.leaf.id
}

output "test_surface" {
  value = {
    ca_config_type   = one([for c in oci_certificates_management_certificate_authority.root.certificate_authority_config : c.config_type])
    ca_signing       = one([for c in oci_certificates_management_certificate_authority.root.certificate_authority_config : c.signing_algorithm])
    ca_cn            = one([for s in oci_certificates_management_certificate_authority.root.certificate_authority_config[0].subject : s.common_name])
    leaf_config_type = one([for c in oci_certificates_management_certificate.leaf.certificate_config : c.config_type])
    leaf_not_after   = one([for v in oci_certificates_management_certificate.leaf.certificate_config[0].validity : v.time_of_validity_not_after])
  }
}
