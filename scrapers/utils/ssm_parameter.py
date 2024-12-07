import boto3

def get_ssm_parameter_value(parameter_path):
    """
    Fetch and decrypt a parameter value from AWS Systems Manager Parameter Store.
    
    Args:
        parameter_path (str): The full path of the parameter in SSM
            
    Returns:
        str: The decrypted parameter value
            
    Raises:
        ValueError: If parameter_path is None or empty
        Exception: If parameter fetch fails
    """
    if not parameter_path:
        raise ValueError("SSM parameter path cannot be empty")
        
    try:
        ssm_client = boto3.client('ssm')
        
        response = ssm_client.get_parameter(
            Name=parameter_path,
            WithDecryption=True
        )
        
        parameter_value = response['Parameter']['Value']
        
        return parameter_value
        
    except Exception as e:
        raise 
