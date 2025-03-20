# EventBridge rule
resource "aws_cloudwatch_event_rule" "verify_account_data_job" {
  name        = "${var.environment}-Verify-Account-Data-job-${random_id.random_id.hex}"
  description = "Schedule for Account Data Verification Job at 3AM PST (11AM UTC) everyday"
  # 11AM UTC = 3AM PST everyday
  schedule_expression = "cron(0 11 * * ? *)"
  state               = "DISABLED"

  tags = {
    Environment = var.environment
    Terraform   = "true"
  }
}

# EventBridge target
resource "aws_cloudwatch_event_target" "verify_account_data_ecs_task" {
  rule      = aws_cloudwatch_event_rule.verify_account_data_job.name
  target_id = "VerifyAccountDataJob"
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
        command = ["verify_account_data"]
      }
    ]
  })
}

