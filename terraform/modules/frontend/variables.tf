variable "image" {
  type    = string
  default = "hassoun2026/eventmanager-frontend:latest"
}

variable "laptop_a_ip" {
  type    = string
  default = "100.112.80.77"
}

variable "replicas" {
  type    = number
  default = 2
}