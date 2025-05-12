# EventBridge rule
resource "aws_cloudwatch_event_rule" "agile_rpa_job" {
  name        = "${var.environment}-Agile-RPA-job-${random_id.random_id.hex}"
  description = "Schedule for Agile RPA Data Checking Job runs at 12AM, 9AM, and 5PM PST."
  # 8AM, 17:00, and 1AM UTC = 12AM, 9AM, and 5PM PST
  schedule_expression = "cron(0 1,8,17 * * ? *)"
  state               = "ENABLED"

  tags = {
    Environment = var.environment
    Terraform   = "true"
  }
}


# EventBridge target
resource "aws_cloudwatch_event_target" "agile_rpa_ecs_task" {
  rule      = aws_cloudwatch_event_rule.agile_rpa_job.name
  target_id = "AgileRPAJobTarget"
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
        command = ["agile_rpa_job"]
      }
    ]
  })
}

