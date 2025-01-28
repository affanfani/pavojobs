# EventBridge rule
resource "aws_cloudwatch_event_rule" "voided_application_rpa_job" {
  name        = "${var.environment}-Voided-Application-RPA-job-${random_id.random_id.hex}"
  description = "Schedule for Voided Application RPA JOb at 3AM EST everyday"
  # 8AM UTC = 3AM EST everyday
  schedule_expression = "cron(0 8 * * ? *)"
  state               = "DISABLED"

  tags = {
    Environment = var.environment
    Terraform   = "true"
  }
}


# EventBridge target
resource "aws_cloudwatch_event_target" "voided_application_rpa_ecs_task" {
  rule      = aws_cloudwatch_event_rule.voided_application_rpa_job.name
  target_id = "VoidedApplicationJob"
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
        command = ["voided_application_rpa_job"]
      }
    ]
  })
}

