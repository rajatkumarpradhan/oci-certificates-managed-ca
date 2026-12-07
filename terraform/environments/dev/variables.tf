variable "region" {
  type = string
}

variable "tenancy_ocid" {
  type = string
}

variable "compartment_ocid" {
  type = string
}

variable "alarm_email" {
  type = string
}

variable "ca_common_name" {
  type = string
}

variable "leaf_common_name" {
  type = string
}

variable "leaf_validity_not_after" {
  type = string
}

variable "user_ocid" {
  type    = string
  default = null
}

variable "fingerprint" {
  type    = string
  default = null
}

variable "private_key_path" {
  type    = string
  default = null
}
