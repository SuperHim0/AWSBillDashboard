output "instance_id" {
  value = aws_instance.dashboard_host.id
}

output "public_ip" {
  value = aws_instance.dashboard_host.public_ip
}
