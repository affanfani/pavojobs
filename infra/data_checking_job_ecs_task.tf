module "data_checking_job_container" {
  source  = "terraform-aws-modules/ecs/aws//modules/container-definition"
  version = "5.9.3"

  name      = "${var.environment}-data_checking_job"
  cpu       = 512
  memory    = 1024
  essential = true
  image     = "${module.ins_reg_jobs_ecr.repository_url}:latest"

  command = ["data_checking_job"]

  # Since this appears to be a job/task rather than a service,                      
  # we do not need port mappings                                                    

  # Environment logging configuration                                               
  enable_cloudwatch_logging = true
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
    ENVIRONMENT = var.environment
    Terraform   = "true"
  }
}


resource "aws_ecs_task_definition" "data_checking_job" {
  family = "${var.environment}-data-checking-job"
  container_definitions = jsonencode([
    module.data_checking_job_container.container_definition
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
    ENVIRONMENT = var.environment
    Terraform   = "true"
  }
}
