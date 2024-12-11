# Scraper parameters
resource "aws_ssm_parameter" "scraper_url" {
  name        = "/${var.environment}/insurance_regulatory_jobs/scraper/url"
  description = "URL for the insurance regulatory scraper"
  type        = "SecureString"
  value       = "dummy"

  lifecycle {
    ignore_changes = [value]
  }
}

resource "aws_ssm_parameter" "scraper_username" {
  name        = "/${var.environment}/insurance_regulatory_jobs/scraper/username"
  description = "Username for the insurance regulatory scraper"
  type        = "SecureString"
  value       = "dummy"

  lifecycle {
    ignore_changes = [value]
  }
}

resource "aws_ssm_parameter" "scraper_password" {
  name        = "/${var.environment}/insurance_regulatory_jobs/scraper/password"
  description = "Password for the insurance regulatory scraper"
  type        = "SecureString"
  value       = "dummy"

  lifecycle {
    ignore_changes = [value]
  }
}

# Pavo API parameters
resource "aws_ssm_parameter" "pavo_api_url" {
  name        = "/${var.environment}/insurance_regulatory_jobs/pavo/api-url"
  description = "URL for the Pavo API"
  type        = "SecureString"
  value       = "dummy"

  lifecycle {
    ignore_changes = [value]
  }
}

resource "aws_ssm_parameter" "pavo_api_token" {
  name        = "/${var.environment}/insurance_regulatory_jobs/pavo/api-token"
  description = "Authentication token for the Pavo API"
  type        = "SecureString"
  value       = "dummy"

  lifecycle {
    ignore_changes = [value]
  }
}

resource "aws_ssm_parameter" "pavo_api_partner" {
  name        = "/${var.environment}/insurance_regulatory_jobs/pavo/api-partner"
  description = "Partner for the Pavo API"
  type        = "SecureString"
  value       = "dummy"

  lifecycle {
    ignore_changes = [value]
  }
}

# Slack parameters
resource "aws_ssm_parameter" "slack_token" {
  name        = "/${var.environment}/insurance_regulatory_jobs/slack/token"
  description = "Authentication token for Slack integration"
  type        = "SecureString"
  value       = "dummy"

  lifecycle {
    ignore_changes = [value]
  }
}

resource "aws_ssm_parameter" "slack_channel" {
  name        = "/${var.environment}/insurance_regulatory_jobs/slack/channel"
  description = "Slack channel to post messages"
  type        = "SecureString"
  value       = "dummy"

  lifecycle {
    ignore_changes = [value]
  }
}
