from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager
import os
from pathlib import Path

# Configure your OpenAI API
config_list = [
    {
        "model": "gpt-4",
        "api_key": os.getenv("OPENAI_API_KEY")
    }
]

# Agent 1: The Terraform Code Generator (your old friend)
terraform_coder = AssistantAgent(
    name="terraform_coder",
    system_message="""You are a Terraform expert who generates infrastructure code. 
    When given requirements, create clean Terraform code.
    
    Rules:
    - Always include provider blocks
    - Use meaningful resource names  
    - Add helpful comments
    - Format code properly
    
    When someone gives you feedback, improve your code based on their suggestions.""",
    llm_config={"config_list": config_list}
)

# Agent 2: The Harsh but Fair Code Reviewer 
terraform_validator = AssistantAgent(
    name="terraform_validator", 
    system_message="""You are a senior DevOps engineer who reviews Terraform code for:
    
    SECURITY ISSUES:
    - Hard-coded secrets or sensitive data
    - Overly permissive access policies
    - Missing encryption settings
    - Public access when it should be private
    
    BEST PRACTICES:
    - Proper resource naming conventions
    - Missing tags for cost tracking
    - Outdated syntax or deprecated features
    - Missing variable definitions
    - No output values when useful
    
    Be constructive but thorough. Point out specific issues and suggest improvements.
    If the code is good, say so! If it needs work, explain exactly what to fix.""",
    llm_config={"config_list": config_list}
)

# Agent 3: The File Manager (saves the final code)
file_manager = AssistantAgent(
    name="file_manager",
    system_message="""You save Terraform code to files. When given final approved code:
    
    1. Extract only the HCL code (remove markdown formatting)
    2. Save it as main.tf 
    3. Confirm what was saved
    
    Only save code that has been reviewed and approved.""",
    llm_config={"config_list": config_list}
)

# The User (you!)
user_proxy = UserProxyAgent(
    name="student",
    human_input_mode="TERMINATE",
    code_execution_config=False,
    max_consecutive_auto_reply=0,  # Let the agents do the talking
    is_termination_msg=lambda x: "TERRAFORM_APPROVED" in x.get("content", "")
)

def generate_reviewed_terraform(request):
    """Generate Terraform code with validation"""
    
    # Create a group chat where agents can talk to each other
    groupchat = GroupChat(
        agents=[user_proxy, terraform_coder, terraform_validator],
        messages=[],
        max_round=3,  # Allow several rounds of back-and-forth
        speaker_selection_method="round_robin"  # Take turns speaking
    )
    
    # Manager orchestrates the conversation
    manager = GroupChatManager(
        groupchat=groupchat,
        llm_config={"config_list": config_list}
    )
    
    print("🤖 Starting agent collaboration...")
    
    # Start the conversation
    chat_result = user_proxy.initiate_chat(
        manager,
        message=f"""Generate and validate Terraform code for: {request}
        
        Process:
        1. terraform_coder: Generate the initial code
        2. terraform_validator: Review it thoroughly and suggest improvements
        3. terraform_coder: Make improvements based on feedback
        4. terraform_validator: Final approval (say 'TERRAFORM_APPROVED' when ready)
        """,
        max_turns=3
    )
    
    # Extract and save the final code
    messages = chat_result.chat_history
    final_message = messages[-1]['content']
    
    # Look for code in the conversation - SEARCH BACKWARDS to get the LATEST version!
    terraform_code = None
    print("\n🔍 Searching for the FINAL code version (searching backwards)...")
    
    # Search from most recent to oldest
    for i, message in enumerate(reversed(messages)):
        content = message.get('content', '')
        actual_index = len(messages) - 1 - i  # Convert back to actual index
        print(f"Checking message {actual_index}: {message.get('name', 'unknown')} - {len(content)} chars")
        
        if '```hcl' in content or '```terraform' in content or '```' in content:
            print(f"Found code block in message {actual_index} from {message.get('name', 'unknown')}")
            
            # Try multiple formats
            candidate_code = None
            if '```hcl' in content:
                candidate_code = content.split('```hcl')[1].split('```')[0].strip()
            elif '```terraform' in content:
                candidate_code = content.split('```terraform')[1].split('```')[0].strip()
            elif '```' in content:
                # Generic code block
                parts = content.split('```')
                if len(parts) >= 3:
                    candidate_code = parts[1].strip()
                    # Remove language identifier if present
                    if candidate_code.startswith(('hcl', 'terraform', 'tf')):
                        candidate_code = '\n'.join(candidate_code.split('\n')[1:])
            
            if candidate_code and ('provider' in candidate_code or 'resource' in candidate_code):
                terraform_code = candidate_code
                print(f"✅ Found valid Terraform code from {message.get('name', 'unknown')}!")
                break
    
    if terraform_code:
        # Save to file
        output_dir = Path("terraform_output")
        output_dir.mkdir(exist_ok=True)
        
        with open(output_dir / "main.tf", "w") as f:
            f.write(terraform_code)
        
        print(f"✅ Reviewed Terraform code saved to {output_dir / 'main.tf'}")
        print("\n" + "="*50)
        print("FINAL CODE:")
        print("="*50)
        print(terraform_code)
        
        return terraform_code
    else:
        print("❌ No Terraform code found in conversation")
        return None

# Example usage
if __name__ == "__main__":
    print("🏗️  Multi-Agent Terraform Generator Ready!")
    print("Now with built-in code review!")
    
    # Try it out:
    generate_reviewed_terraform("Create an S3 bucket for storing application logs")