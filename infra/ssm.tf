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

# Agile parameters
resource "aws_ssm_parameter" "agile_url" {
  name        = "/${var.environment}/insurance_regulatory_jobs/agile/url"
  description = "URL for the Agile system"
  type        = "SecureString"
  value       = "dummy"

  lifecycle {
    ignore_changes = [value]
  }
}

resource "aws_ssm_parameter" "agile_username" {
  name        = "/${var.environment}/insurance_regulatory_jobs/agile/username"
  description = "Username for the Agile system"
  type        = "SecureString"
  value       = "dummy"

  lifecycle {
    ignore_changes = [value]
  }
}

resource "aws_ssm_parameter" "agile_password" {
  name        = "/${var.environment}/insurance_regulatory_jobs/agile/password"
  description = "Password for the Agile system"
  type        = "SecureString"
  value       = "dummy"

  lifecycle {
    ignore_changes = [value]
  }
}

# Capital parameters
resource "aws_ssm_parameter" "capital_url" {
  name        = "/${var.environment}/insurance_regulatory_jobs/capital/url"
  description = "URL for the Capital system"
  type        = "SecureString"
  value       = "dummy"

  lifecycle {
    ignore_changes = [value]
  }
}

resource "aws_ssm_parameter" "capital_username" {
  name        = "/${var.environment}/insurance_regulatory_jobs/capital/username"
  description = "Username for the Capital system"
  type        = "SecureString"
  value       = "dummy"

  lifecycle {
    ignore_changes = [value]
  }
}

resource "aws_ssm_parameter" "capital_password" {
  name        = "/${var.environment}/insurance_regulatory_jobs/capital/password"
  description = "Password for the Capital system"
  type        = "SecureString"
  value       = "dummy"

  lifecycle {
    ignore_changes = [value]
  }
}

# FirstLink API parameters
resource "aws_ssm_parameter" "firstlink_api_url" {
  name        = "/${var.environment}/insurance_regulatory_jobs/firstlink/api-url"
  description = "URL for the FirstLink API (getCustomerAccountInfo endpoint)"
  type        = "SecureString"
  value       = "dummy"

  lifecycle {
    ignore_changes = [value]
  }
}

resource "aws_ssm_parameter" "firstlink_api_key" {
  name        = "/${var.environment}/insurance_regulatory_jobs/firstlink/api-key"
  description = "API key for FirstLink authentication"
  type        = "SecureString"
  value       = "dummy"

  lifecycle {
    ignore_changes = [value]
  }
}

resource "aws_ssm_parameter" "firstlink_api_secret" {
  name        = "/${var.environment}/insurance_regulatory_jobs/firstlink/api-secret"
  description = "API secret for FirstLink authentication"
  type        = "SecureString"
  value       = "dummy"

  lifecycle {
    ignore_changes = [value]
  }
}
