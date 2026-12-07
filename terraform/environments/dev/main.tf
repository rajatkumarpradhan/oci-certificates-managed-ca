module "certificates" {
  source                  = "../../modules/certificates"
  compartment_ocid        = var.compartment_ocid
  ca_common_name          = var.ca_common_name
  leaf_common_name        = var.leaf_common_name
  leaf_validity_not_after = var.leaf_validity_not_after
}

module "events" {
  source           = "../../modules/events"
  compartment_ocid = var.compartment_ocid
  alarm_email      = var.alarm_email
}
