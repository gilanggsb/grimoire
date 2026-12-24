resource "aws_security_group" "lb" {
  name   = "parcel-lb"
  vpc_id = var.vpc_id

  ingress {
    description = "HTTPS from the internet"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_security_group" "db" {
  name   = "parcel-db"
  vpc_id = var.vpc_id

  ingress {
    description = "Postgres"
    from_port   = 5432
    to_port     = 5432
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_db_instance" "main" {
  identifier             = "parcel-prod"
  engine                 = "postgres"
  instance_class         = "db.t3.medium"
  allocated_storage      = 50
  storage_encrypted      = true
  username               = "parcel"
  password               = var.db_password
  vpc_security_group_ids = [aws_security_group.db.id]
}
