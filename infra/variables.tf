variable "aws_region" {
  type    = string
  default = "us-east-1"
}

variable "instance_type" {
  type        = string
  default     = "t2.micro"
  description = "t2.micro / t3.micro (750 hrs/mo Free Tier for first 12 months only)"
}

variable "ami_id" {
  type        = string
  description = "Ubuntu 24.04 LTS AMI ID for your target region"
}

variable "key_name" {
  type        = string
  description = "Existing EC2 SSH key pair name"
}

variable "allowed_ssh_cidr" {
  type        = string
  description = "Your public IP in CIDR format (e.g. 203.0.113.10/32). Never use 0.0.0.0/0."
}

variable "allowed_http_cidr" {
  type        = string
  description = "Your public IP in CIDR format to keep the dashboard private."
}
