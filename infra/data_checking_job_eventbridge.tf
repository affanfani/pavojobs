# EventBridge rule
resource "aws_cloudwatch_event_rule" "data_checking_job" {
  name        = "${var.environment}-data-checking-job-${random_id.random_id.hex}"
  description = "Schedule for Insurance Regulatory Data Checking Job"
  # schedule_expression = "rate(2 minutes)" # testing
  # cron for 3 AM ETC everyday
  schedule_expression = "cron(0 3 * * ? *)"
  state               = "ENABLED"

  tags = {
    Environment = var.environment
    Terraform   = "true"
  }
}


# EventBridge target
resource "aws_cloudwatch_event_target" "ecs_task" {
  rule      = aws_cloudwatch_event_rule.data_checking_job.name
  target_id = "DataCheckingJob"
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

  #   input = jsonencode({
  #     containerOverrides = [
  #       {
  #         name    = "${var.environment}-insurance-regulatory-jobs"
  #         command = ["python", "data_checking_job.py"]
  #       }
  #     ]
  #   })
}

