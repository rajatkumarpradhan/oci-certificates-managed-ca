resource "oci_ons_notification_topic" "cert_alerts" {
  compartment_id = var.compartment_ocid
  name           = "certificate-expiry-alerts"
}

resource "oci_ons_subscription" "email" {
  compartment_id = var.compartment_ocid
  topic_id       = oci_ons_notification_topic.cert_alerts.id
  protocol       = "EMAIL"
  endpoint       = var.alarm_email
}

resource "oci_events_rule" "certificate_expiring" {
  compartment_id = var.compartment_ocid
  display_name   = "certificate-expiring"
  is_enabled     = true
  condition = jsonencode({
    eventType = [
      "com.oraclecloud.certificates.certificateexpiry",
      "com.oraclecloud.certificates.certificateauthorityexpiry",
    ]
  })

  actions {
    action {
      action_type = "ONS"
      is_enabled  = true
      topic_id    = oci_ons_notification_topic.cert_alerts.id
      description = "notify on certificate or CA expiry events"
    }
  }

  freeform_tags = {
    project = "oci-certificates-managed-ca"
  }
}
