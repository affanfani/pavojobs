# EventBridge rule for FirstLink Status Sync
resource "aws_cloudwatch_event_rule" "firstlink_status_sync_job" {
  name        = "${var.environment}-FirstLink-Status-Sync-job-${random_id.random_id.hex}"
  description = "Schedule for FirstLink Status Sync Job runs daily at 6 AM Central Time."
  # 12:00 UTC = 6:00 AM Central Time (CST is UTC-6)
  schedule_expression = "cron(0 12 * * ? *)"
  state               = "DISABLED"

  tags = {
    Environment = var.environment
    Terraform   = "true"
  }
}

# EventBridge target
resource "aws_cloudwatch_event_target" "firstlink_status_sync_ecs_task" {
  rule      = aws_cloudwatch_event_rule.firstlink_status_sync_job.name
  target_id = "FirstLinkStatusSyncJobTarget"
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
        command = ["firstlink_status_sync"]
      }
    ]
  })
}
