output "topic_id" {
  value = oci_ons_notification_topic.cert_alerts.id
}

output "test_surface" {
  value = {
    rule_enabled  = oci_events_rule.certificate_expiring.is_enabled
    action_is_ons = one([for a in oci_events_rule.certificate_expiring.actions[0].action : a.action_type]) == "ONS"
    dest_is_topic = one([for a in oci_events_rule.certificate_expiring.actions[0].action : a.topic_id]) == oci_ons_notification_topic.cert_alerts.id
  }
}
