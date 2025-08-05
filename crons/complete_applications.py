import os
import asyncio
from utils.data_verify import set_applications_completed, check_applications_for_completion
from utils.logging import Logger
from utils.slack import Slack

logger = Logger(level=os.environ.get("ENV", "LOCAL"))

async def complete_applications():
    logger.info("Starting process to check and complete eligible applications...")
    slack_util = Slack()
    
    # Check if DRY_RUN mode is enabled
    dry_run = os.environ.get("DRY_RUN", "false").lower() == "true"
    
    if dry_run:
        logger.info("🔍 DRY RUN MODE - No changes will be made")
    
    try:
        if dry_run:
            # Call API to check applications without updating
            response = await check_applications_for_completion()
        else:
            # Call API to process and update applications
            response = await set_applications_completed()
        
        if response.status_code == 200:
            result = response.json()
            
            # Extract detailed information
            total_active = result.get("total_active", 0)
            eligible_count = result.get("eligible_count", 0)
            pending_payments_count = result.get("pending_payments_count", 0)
            active_policies_count = result.get("active_policies_count", 0)
            completed_count = result.get("completed_count", 0) if not dry_run else 0
            
            # Build detailed message
            if dry_run:
                message = f"""
🔍 **DRY RUN - Application Completion Check**
• Total Active Applications: {total_active}
• Eligible for Completion: {eligible_count}
• Blocked by Pending Payments: {pending_payments_count}
• Blocked by Active Policies: {active_policies_count}

⚠️ No changes were made. Remove DRY_RUN flag to process applications.
                """
            else:
                message = f"""
✅ **Application Completion Job Completed**
• Total Active Applications: {total_active}
• Successfully Completed: {completed_count}
• Skipped (Pending Payments): {pending_payments_count}
• Skipped (Active Policies): {active_policies_count}
                """
            
            logger.info(message)
            slack_util.send_message(message.strip(), "#rpa-job-alert")
            
            # Log individual application details if provided
            if "application_details" in result:
                for detail in result["application_details"]:
                    logger.info(f"Application {detail['id']}: {detail['status']} - {detail['reason']}")
                    
        else:
            error_message = f"Unexpected status code: {response.status_code}, Response: {response.text}"
            logger.error(error_message)
            raise ValueError(error_message)
            
    except Exception as e:
        mode_text = " (DRY RUN)" if dry_run else ""
        logger.error(f"Error in complete applications process{mode_text}: {str(e)}")
        slack_util.send_message(
            f"❌ Error completing applications{mode_text}: {str(e)}", "#rpa-job-alert"
        )
        raise

if __name__ == "__main__":
    try:
        asyncio.run(complete_applications())
    except Exception as e:
        logger.error(f"Critical error in complete applications process: {str(e)}")