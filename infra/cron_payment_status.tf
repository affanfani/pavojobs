# EventBridge rule
resource "aws_cloudwatch_event_rule" "payment_status" {
  name        = "${var.environment}-Payment-Status-${random_id.random_id.hex}"
  description = "Schedule for Payment Status Verification at 3AM EST (8AM UTC) everyday"
  # 11AM UTC = 3AM PST everyday
  schedule_expression = "cron(0 8 * * ? *)"
  state               = "ENABLED"

  tags = {
    Environment = var.environment
    Terraform   = "true"
  }
}

# EventBridge target
resource "aws_cloudwatch_event_target" "payment_status_ecs_task" {
  rule      = aws_cloudwatch_event_rule.payment_status.name
  target_id = "PaymentStatus"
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
        command = ["payment_status"]
      }
    ]
  })
} 