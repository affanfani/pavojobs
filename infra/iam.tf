#--------------------------------------------------                         
# ECS IAM Task role                                                         
#------------------------------------------------                           
module "ecs_task_role" {                                                    
  source  = "terraform-aws-modules/iam/aws//modules/iam-assumable-role"     
  version = "~> 4.5"                                                        
                                                                            
  trusted_role_services = [                                                 
    "ecs-tasks.amazonaws.com"                                               
  ]                                                                         
                                                                            
  role_requires_mfa       = false                                           
  create_role             = true                                            
  create_instance_profile = true                                            
                                                                            
  role_name = "ins-reg-jobs-ecs-task-role-${random_id.random_id.hex}"                    
                                                                            
  custom_role_policy_arns = [                                               
    "arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy",
    aws_iam_policy.task_policy.arn
                                                                            
  ]                                                                         
                                                                            
}                                                                           
                                                                            
module "ecs_task_execution_role" {                                          
  source  = "terraform-aws-modules/iam/aws//modules/iam-assumable-role"     
  version = "~> 4.5"                                                        
                                                                            
  trusted_role_services = [                                                 
    "ecs-tasks.amazonaws.com"                                               
  ]                                                                         
                                                                            
  role_requires_mfa       = false                                           
  create_role             = true                                            
  create_instance_profile = true                                            
                                                                            
  role_name = "ins-reg-jobs-ecs-task-execution-role-${random_id.random_id.hex}"          
                                                                            
  custom_role_policy_arns = [                                               
    "arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy" 

                                                                            
  ]                                                                         
                                                                            
}                                                                           

resource "aws_iam_policy" "task_policy" {
  name = "ins-reg-jobs-task-policy-${random_id.random_id.hex}"
  
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "ssm:GetParameter",
          "ssm:GetParameters",
          "ssm:GetParametersByPath"
        ]
        Resource = [
          "arn:aws:ssm:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:parameter/*"
        ]
      },
      {
        Effect = "Allow"
        Action = [
          "logs:CreateLogStream",
          "logs:PutLogEvents"
        ]
        Resource = [
          "${aws_cloudwatch_log_group.insurance_regulatory_jobs.arn}:*"
        ]
      }
    ]
  })
}

data "aws_caller_identity" "current" {}

resource "aws_iam_policy" "eventbridge_ecs_policy" {
  name = "ins-reg-jobs-eventbridge-policy-${random_id.random_id.hex}"
  
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "ecs:RunTask"
        ]
        Resource = [
          "arn:aws:ecs:*:318108814388:task-definition/dev-insurance-regulatory-jobs:*",
          "arn:aws:ecs:*:318108814388:task-definition/dev-insurance-regulatory-jobs"
        ]
        Condition = {
          ArnLike = {
            "ecs:cluster": "arn:aws:ecs:*:318108814388:cluster/dev-insurance-regulatory-jobs-cluster"
          }
        }
      },
      {
        Effect = "Allow"
        Action = "iam:PassRole"
        Resource = ["*"]
        Condition = {
          StringLike = {
            "iam:PassedToService": "ecs-tasks.amazonaws.com"
          }
        }
      }
    ]
  })
}

module "eventbridge_ecs_role" {
  source  = "terraform-aws-modules/iam/aws//modules/iam-assumable-role"
  version = "~> 4.5"

  trusted_role_services = [
    "events.amazonaws.com"
  ]

  role_requires_mfa       = false
  create_role             = true
  create_instance_profile = true

  role_name = "ins-reg-jobs-eventbridge-role-${random_id.random_id.hex}"

  custom_role_policy_arns = [
    aws_iam_policy.eventbridge_ecs_policy.arn
  ]
}