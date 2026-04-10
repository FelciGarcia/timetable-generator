# AWS Infrastructure for Distributed Timetable Generator

provider "aws" {
  region = "us-east-1"
}

# VPC Configuration
resource "aws_vpc" "timetable_vpc" {
  cidr_block           = "10.0.0.0/16"
  enable_dns_hostnames = true
  enable_dns_support   = true

  tags = {
    Name        = "Timetable VPC"
    Environment = "Production"
  }
}

# Internet Gateway
resource "aws_internet_gateway" "timetable_igw" {
  vpc_id = aws_vpc.timetable_vpc.id

  tags = {
    Name = "Timetable Internet Gateway"
  }
}

# Public Subnets
resource "aws_subnet" "public_subnet_1" {
  vpc_id                  = aws_vpc.timetable_vpc.id
  cidr_block              = "10.0.1.0/24"
  availability_zone       = "us-east-1a"
  map_public_ip_on_launch = true

  tags = {
    Name = "Timetable Public Subnet 1"
  }
}

resource "aws_subnet" "public_subnet_2" {
  vpc_id                  = aws_vpc.timetable_vpc.id
  cidr_block              = "10.0.2.0/24"
  availability_zone       = "us-east-1b"
  map_public_ip_on_launch = true

  tags = {
    Name = "Timetable Public Subnet 2"
  }
}

# Private Subnets
resource "aws_subnet" "private_subnet_1" {
  vpc_id                  = aws_vpc.timetable_vpc.id
  cidr_block              = "10.0.3.0/24"
  availability_zone       = "us-east-1a"

  tags = {
    Name = "Timetable Private Subnet 1"
  }
}

resource "aws_subnet" "private_subnet_2" {
  vpc_id                  = aws_vpc.timetable_vpc.id
  cidr_block              = "10.0.4.0/24"
  availability_zone       = "us-east-1b"

  tags = {
    Name = "Timetable Private Subnet 2"
  }
}

# Route Tables
resource "aws_route_table" "public_route_table" {
  vpc_id = aws_vpc.timetable_vpc.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id   = aws_internet_gateway.timetable_igw.id
  }

  tags = {
    Name = "Timetable Public Route Table"
  }
}

resource "aws_route_table" "private_route_table" {
  vpc_id = aws_vpc.timetable_vpc.id

  tags = {
    Name = "Timetable Private Route Table"
  }
}

# Route Table Associations
resource "aws_route_table_association" "public_subnet_1_association" {
  subnet_id      = aws_subnet.public_subnet_1.id
  route_table_id = aws_route_table.public_route_table.id
}

resource "aws_route_table_association" "public_subnet_2_association" {
  subnet_id      = aws_subnet.public_subnet_2.id
  route_table_id = aws_route_table.public_route_table.id
}

resource "aws_route_table_association" "private_subnet_1_association" {
  subnet_id      = aws_subnet.private_subnet_1.id
  route_table_id = aws_route_table.private_route_table.id
}

resource "aws_route_table_association" "private_subnet_2_association" {
  subnet_id      = aws_subnet.private_subnet_2.id
  route_table_id = aws_route_table.private_route_table.id
}

# Security Groups
resource "aws_security_group" "timetable_sg" {
  name        = "timetable-security-group"
  description = "Security group for Timetable Generator services"
  vpc_id      = aws_vpc.timetable_vpc.id

  # HTTP access
  ingress {
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # HTTPS access
  ingress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # Auth Service
  ingress {
    from_port   = 9990
    to_port     = 9990
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # Timetable Service
  ingress {
    from_port   = 9991
    to_port     = 9991
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # Analytics Service
  ingress {
    from_port   = 9992
    to_port     = 9992
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # Frontend
  ingress {
    from_port   = 3000
    to_port     = 3000
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "Timetable Security Group"
  }
}

# ECS Cluster
resource "aws_ecs_cluster" "timetable_cluster" {
  name = "timetable-cluster"

  setting {
    name  = "containerInsights"
    value = "enabled"
  }

  tags = {
    Name = "Timetable ECS Cluster"
  }
}

# Application Load Balancer
resource "aws_lb" "timetable_alb" {
  name               = "timetable-alb"
  internal           = false
  load_balancer_type = "application"
  security_groups    = [aws_security_group.timetable_sg.id]
  subnets            = [aws_subnet.public_subnet_1.id, aws_subnet.public_subnet_2.id]

  tags = {
    Name = "Timetable Application Load Balancer"
  }
}

# Target Groups
resource "aws_lb_target_group" "auth_service_tg" {
  name     = "auth-service-tg"
  port     = 9990
  protocol = "HTTP"
  vpc_id   = aws_vpc.timetable_vpc.id

  health_check {
    enabled             = true
    healthy_threshold   = 2
    interval            = 30
    matcher            = "200"
    path               = "/health"
    port               = 9990
    protocol           = "HTTP"
    timeout             = 5
    unhealthy_threshold = 2
  }

  tags = {
    Name = "Auth Service Target Group"
  }
}

resource "aws_lb_target_group" "timetable_service_tg" {
  name     = "timetable-service-tg"
  port     = 9991
  protocol = "HTTP"
  vpc_id   = aws_vpc.timetable_vpc.id

  health_check {
    enabled             = true
    healthy_threshold   = 2
    interval            = 30
    matcher            = "200"
    path               = "/health"
    port               = 9991
    protocol           = "HTTP"
    timeout             = 5
    unhealthy_threshold = 2
  }

  tags = {
    Name = "Timetable Service Target Group"
  }
}

resource "aws_lb_target_group" "analytics_service_tg" {
  name     = "analytics-service-tg"
  port     = 9992
  protocol = "HTTP"
  vpc_id   = aws_vpc.timetable_vpc.id

  health_check {
    enabled             = true
    healthy_threshold   = 2
    interval            = 30
    matcher            = "200"
    path               = "/health"
    port               = 9992
    protocol           = "HTTP"
    timeout             = 5
    unhealthy_threshold = 2
  }

  tags = {
    Name = "Analytics Service Target Group"
  }
}

# Listener
resource "aws_lb_listener" "http_listener" {
  load_balancer_arn = aws_lb.timetable_alb.arn
  port              = "80"
  protocol          = "HTTP"

  default_action {
    type = "forward"

    forward {
      target_group {
        arn    = aws_lb_target_group.auth_service_tg.arn
        port = 9990
      }
    }
  }

  tags = {
    Name = "HTTP Listener for Auth Service"
  }
}

# ECS Task Definitions
resource "aws_ecs_task_definition" "auth_service" {
  family                   = "timetable"
  network_mode             = "awsvpc"
  requires_compatibilities    = ["FARGATE"]
  cpu                      = "256"
  memory                   = "512"
  execution_role_arn       = aws_iam_role.ecs_task_role.arn
  task_role_arn           = aws_iam_role.ecs_task_role.arn

  container_definitions = jsonencode([
    {
      name  = "auth-service",
      image = "timetable-generator:latest",
      portMappings = [
        {
          containerPort = 9990,
          hostPort      = 9990
        }
      ],
      environment = [
        {
          name  = "SERVICE_NAME",
          value = "auth-service"
        },
        {
          name  = "PORT",
          value = "9990"
        }
      ],
      logConfiguration = {
        logDriver = "awslogs"
        options = {
          "awslogs-group"         = "/ecs/timetable-auth",
          "awslogs-region"        = "us-east-1",
          "awslogs-stream-prefix" = "ecs"
        }
      }
    }
  ])

  tags = {
    Name = "Auth Service Task Definition"
  }
}

resource "aws_ecs_task_definition" "timetable_service" {
  family                   = "timetable"
  network_mode             = "awsvpc"
  requires_compatibilities    = ["FARGATE"]
  cpu                      = "256"
  memory                   = "512"
  execution_role_arn       = aws_iam_role.ecs_task_role.arn
  task_role_arn           = aws_iam_role.ecs_task_role.arn

  container_definitions = jsonencode([
    {
      name  = "timetable-service",
      image = "timetable-generator:latest",
      portMappings = [
        {
          containerPort = 9991,
          hostPort      = 9991
        }
      ],
      environment = [
        {
          name  = "SERVICE_NAME",
          value = "timetable-service"
        },
        {
          name  = "PORT",
          value = "9991"
        },
        {
          name  = "AUTH_SERVICE_URL",
          value = "http://timetable-alb-1234567890.us-east-1.elb.amazonaws.com"
        }
      ],
      logConfiguration = {
        logDriver = "awslogs"
        options = {
          "awslogs-group"         = "/ecs/timetable-timetable",
          "awslogs-region"        = "us-east-1",
          "awslogs-stream-prefix" = "ecs"
        }
      }
    }
  ])

  tags = {
    Name = "Timetable Service Task Definition"
  }
}

resource "aws_ecs_task_definition" "analytics_service" {
  family                   = "timetable"
  network_mode             = "awsvpc"
  requires_compatibilities    = ["FARGATE"]
  cpu                      = "256"
  memory                   = "512"
  execution_role_arn       = aws_iam_role.ecs_task_role.arn
  task_role_arn           = aws_iam_role.ecs_task_role.arn

  container_definitions = jsonencode([
    {
      name  = "analytics-service",
      image = "timetable-generator:latest",
      portMappings = [
        {
          containerPort = 9992,
          hostPort      = 9992
        }
      ],
      environment = [
        {
          name  = "SERVICE_NAME",
          value = "analytics-service"
        },
        {
          name  = "PORT",
          value = "9992"
        },
        {
          name  = "TIMETABLE_SERVICE_URL",
          value = "http://timetable-alb-1234567890.us-east-1.elb.amazonaws.com"
        },
        {
          name  = "AUTH_SERVICE_URL",
          value = "http://timetable-alb-1234567890.us-east-1.elb.amazonaws.com"
        }
      ],
      logConfiguration = {
        logDriver = "awslogs"
        options = {
          "awslogs-group"         = "/ecs/timetable-analytics",
          "awslogs-region"        = "us-east-1",
          "awslogs-stream-prefix" = "ecs"
        }
      }
    }
  ])

  tags = {
    Name = "Analytics Service Task Definition"
  }
}

# ECS Services
resource "aws_ecs_service" "auth_service" {
  name            = "timetable-auth-service"
  cluster         = aws_ecs_cluster.timetable_cluster.id
  task_definition = aws_ecs_task_definition.auth_service.arn
  desired_count  = 1
  launch_type     = "FARGATE"

  network_configuration {
    subnets = [aws_subnet.public_subnet_1.id, aws_subnet.public_subnet_2.id]
    security_groups = [aws_security_group.timetable_sg.id]
    assign_public_ip = true
  }

  load_balancer {
    target_group_arn = aws_lb_target_group.auth_service_tg.arn
    container_name   = "auth-service"
    container_port   = 9990
  }

  tags = {
    Name = "Auth Service ECS Service"
  }
}

resource "aws_ecs_service" "timetable_service" {
  name            = "timetable-timetable-service"
  cluster         = aws_ecs_cluster.timetable_cluster.id
  task_definition = aws_ecs_task_definition.timetable_service.arn
  desired_count  = 1
  launch_type     = "FARGATE"

  network_configuration {
    subnets = [aws_subnet.public_subnet_1.id, aws_subnet.public_subnet_2.id]
    security_groups = [aws_security_group.timetable_sg.id]
    assign_public_ip = true
  }

  load_balancer {
    target_group_arn = aws_lb_target_group.timetable_service_tg.arn
    container_name   = "timetable-service"
    container_port   = 9991
  }

  tags = {
    Name = "Timetable Service ECS Service"
  }
}

resource "aws_ecs_service" "analytics_service" {
  name            = "timetable-analytics-service"
  cluster         = aws_ecs_cluster.timetable_cluster.id
  task_definition = aws_ecs_task_definition.analytics_service.arn
  desired_count  = 1
  launch_type     = "FARGATE"

  network_configuration {
    subnets = [aws_subnet.public_subnet_1.id, aws_subnet.public_subnet_2.id]
    security_groups = [aws_security_group.timetable_sg.id]
    assign_public_ip = true
  }

  load_balancer {
    target_group_arn = aws_lb_target_group.analytics_service_tg.arn
    container_name   = "analytics-service"
    container_port   = 9992
  }

  tags = {
    Name = "Analytics Service ECS Service"
  }
}

# IAM Roles
resource "aws_iam_role" "ecs_task_role" {
  name = "TimetableECSTaskRole"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Service = "ecs-tasks.amazonaws.com"
        }
        Action = [
          "sts:AssumeRole"
        ]
        Condition = {
          StringEquals = {
            "ecs:cluster" = aws_ecs_cluster.timetable_cluster.name
          }
        }
      }
    ]
  })

  inline_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents"
        ]
        Resource = "arn:aws:logs:*:log-group:/ecs/timetable-*:log-stream:*"
      }
    ]
  })

  tags = {
    Name = "Timetable ECS Task Role"
  }
}

# Outputs
output "vpc_id" {
  description = "VPC ID"
  value       = aws_vpc.timetable_vpc.id
}

output "cluster_name" {
  description = "ECS Cluster Name"
  value       = aws_ecs_cluster.timetable_cluster.name
}

output "load_balancer_dns" {
  description = "Load Balancer DNS Name"
  value       = aws_lb.timetable_alb.dns_name
}
