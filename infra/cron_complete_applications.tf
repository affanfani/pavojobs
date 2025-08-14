# EventBridge rule for completing applications
resource "aws_cloudwatch_event_rule" "complete_applications" {
  name        = "${var.environment}-Complete-Applications-${random_id.random_id.hex}"
  description = "Check and complete eligible applications daily at 2AM EST (7AM UTC)"
  # Run daily at 2AM EST
  schedule_expression = "cron(0 7 * * ? *)"
  state               = "ENABLED"

  tags = {
    Environment = var.environment
    Terraform   = "true"
  }
}

# EventBridge target
resource "aws_cloudwatch_event_target" "complete_applications_ecs_task" {
  rule      = aws_cloudwatch_event_rule.complete_applications.name
  target_id = "CompleteApplications"
  arn       = module.ecs_cluster.arn
  role_arn  = module.eventbridge_ecs_role.iam_role_arn

  ecs_target {
    task_definition_arn = aws_ecs_task_definition.data_checking_job.arn
    task_count          = 1
    launch_type         = "FARGATE"

    network_configuration {
      subnets          = var.private_subnet_ids
      security_groups  = [module.ins_reg_jobs_sg.security_group_id]
      assign_public_ip = false
    }
  }

  input = jsonencode({
    containerOverrides = [
      {
        name    = "${var.environment}-data_checking_job"
        command = ["complete_applications"]
        environment = [
          {
            name  = "DRY_RUN"
            value = var.environment == "dev" ? "true" : "true"  # Default to dry run in dev and production at the start.
          }
        ]
      }
    ]
  })
}
