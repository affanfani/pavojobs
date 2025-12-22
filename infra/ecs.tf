module "ecs_cluster" {
  source = "terraform-aws-modules/ecs/aws//modules/cluster"
  version = "5.9.3"

  cluster_name = "${var.environment}-insurance-regulatory-jobs-cluster"

  # Capacity provider - using only regular Fargate
  fargate_capacity_providers = {
    FARGATE = {
      default_capacity_provider_strategy = {
        weight = 100
        base   = 1
      }
    }
  }

  #  tags = local.tags
}


output "ins_reg_jobs_ecs_cluster_arn" {
  value = module.ecs_cluster.arn
}
# output "ecs_cluster_name" {
#   value = module.insurance_regulatory_jobs_container.container_definition
# }

module "insurance_regulatory_jobs_container" {
  source  = "terraform-aws-modules/ecs/aws//modules/container-definition"
  version = "5.9.3"

  name      = "${var.environment}-insurance-regulatory-jobs"
  cpu       = 512
  memory    = 1024
  essential = true
  image     = "${module.ins_reg_jobs_ecr.repository_url}:latest"

  command = ["example_1"]

  # Since this appears to be a job/task rather than a service, 
  # we do not need port mappings

  # Environment logging configuration
  enable_cloudwatch_logging = false
  log_configuration = {
    logDriver = "awslogs"
    options = {
      "awslogs-group"         = "/ecs/${var.environment}-insurance-regulatory-jobs"
      "awslogs-region"        = data.aws_region.current.name
      "awslogs-stream-prefix" = "ecs"
    }
  }

  # For python applications, we typically don't need root filesystem access
  readonly_root_filesystem = true

  # Set a memory reservation to help with container placement
  memory_reservation = 512

  # Add environment variables if needed
  environment = [
    {
      name  = "ENVIRONMENT"
      value = var.environment
    }
  ]

  tags = {
    Environment = var.environment
    Terraform   = "true"
  }
}

# Create CloudWatch Log Group for container logs
resource "aws_cloudwatch_log_group" "insurance_regulatory_jobs" {
  name              = "/ecs/${var.environment}-insurance-regulatory-jobs"
  retention_in_days = 365

  tags = {
    Environment = var.environment
    Terraform   = "true"
  }
}

# Get current region for log configuration
data "aws_region" "current" {}

resource "aws_ecs_task_definition" "insurance_regulatory_jobs" {
  family = "${var.environment}-insurance-regulatory-jobs"
  container_definitions = jsonencode([
    module.insurance_regulatory_jobs_container.container_definition
  ])

  requires_compatibilities = ["FARGATE"]
  network_mode             = "awsvpc"
  cpu                      = 512
  memory                   = 1024
  execution_role_arn       = module.ecs_task_execution_role.iam_role_arn
  task_role_arn            = module.ecs_task_role.iam_role_arn

  runtime_platform {
    operating_system_family = "LINUX"
    cpu_architecture        = "X86_64"
  }

  tags = {
    Environment = var.environment
    Terraform   = "true"
  }
}

