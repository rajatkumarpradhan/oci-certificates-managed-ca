output "ca_id" {
  value = module.certificates.ca_id
}

output "certificate_id" {
  value = module.certificates.certificate_id
}

output "alerts_topic_id" {
  value = module.events.topic_id
}
