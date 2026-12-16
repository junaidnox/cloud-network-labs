terraform {
  required_version = ">= 1.7.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "5.100.0"
    }
  }
}

provider "aws" {
  region = "eu-north-1"
}

resource "aws_vpc" "lab" {
  cidr_block = "10.42.0.0/16"
  tags       = { Name = "orders-lab" }
}

resource "aws_subnet" "backend" {
  vpc_id                  = aws_vpc.lab.id
  cidr_block              = "10.42.2.0/24"
  map_public_ip_on_launch = false
}

resource "aws_security_group" "app" {
  name_prefix = "orders-app-"
  vpc_id      = aws_vpc.lab.id
}

resource "aws_security_group" "db" {
  name_prefix = "orders-db-"
  vpc_id      = aws_vpc.lab.id
}

resource "aws_vpc_security_group_ingress_rule" "from_app" {
  security_group_id            = aws_security_group.db.id
  referenced_security_group_id = aws_security_group.app.id
  ip_protocol                  = "tcp"
  from_port                    = 5432
  to_port                      = 5432
}

resource "aws_vpc_security_group_egress_rule" "to_db" {
  security_group_id            = aws_security_group.app.id
  referenced_security_group_id = aws_security_group.db.id
  ip_protocol                  = "tcp"
  from_port                    = 5432
  to_port                      = 5432
}
