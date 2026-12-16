mock_provider "aws" {}

run "orders_boundary" {
  command = apply
  assert {
    condition     = !aws_subnet.backend.map_public_ip_on_launch
    error_message = "Backend instances must not receive public IPv4 addresses by default."
  }
  assert {
    condition = (
      aws_vpc_security_group_ingress_rule.from_app.referenced_security_group_id == aws_security_group.app.id &&
      aws_vpc_security_group_ingress_rule.from_app.security_group_id == aws_security_group.db.id &&
      aws_vpc_security_group_ingress_rule.from_app.ip_protocol == "tcp" &&
      aws_vpc_security_group_ingress_rule.from_app.from_port == 5432 &&
      aws_vpc_security_group_ingress_rule.from_app.to_port == 5432
    )
    error_message = "Only allow PostgreSQL traffic from the app security group."
  }
  assert {
    condition = (
      aws_vpc_security_group_egress_rule.to_db.referenced_security_group_id == aws_security_group.db.id &&
      aws_vpc_security_group_egress_rule.to_db.security_group_id == aws_security_group.app.id &&
      aws_vpc_security_group_egress_rule.to_db.ip_protocol == "tcp" &&
      aws_vpc_security_group_egress_rule.to_db.from_port == 5432 &&
      aws_vpc_security_group_egress_rule.to_db.to_port == 5432
    )
    error_message = "Check the app egress destination and port."
  }
}
