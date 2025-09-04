from typing import TypedDict, List
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
#from langchain.schema import HumanMessage, SystemMessage This is old
from langchain_core.messages import HumanMessage, SystemMessage


class TerraformWorkflowState(TypedDict):
  #  requirements: str
  #  generated_code: str
  #  security_issues: List[str]
  #  compliance_issues: List[str]
  #  human_feedback: str
  #  final_code: str
  #  approval_status: str
  #  iteration_count: int
    user_request: str           # What the user wants
    generated_content: str      # What the generator creates
    review_feedback: str        # What the reviewer says
    is_approved: bool   


#define llm

llm = ChatOpenAI(model="gpt-4", temperature=0.1)

# define a tyerraform generator node

def terraform_generator(state: TerraformWorkflowState):
    """Generates Terraform configuration based on the provided requirement"""
    system_prompt = """You are a Terraform expert. Generate clean, production-ready Terraform code based on the requirements.
    Follow these principles:
    - Use variables for configurable values
    - Include proper resource naming conventions
    - Add appropriate tags
    - Use data sources when appropriate
    - Include outputs for important values
    
    """
    human_prompt =f"Please create: {state}"
  #  if state.get("human_fe edback"):
  #      human_prompt += f"\nPrevious feedback to address: {state['human_feedback']}"
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=human_prompt)
    ]
    response = llm.invoke(messages)
    return {
        **state,
        "generated_content": response.content,
      #  "iteration_count": state["iteration_count"] + 1
    }
    

def security_reviewer(state: TerraformWorkflowState):
    """Reviews the generated Terraform configuration for security issues"""
    system_prompt = """You are a Terraform expert reviewing Terraform code. 
    Identify potential issues and provide specific recommendations.
        """
    human_prompt = f"""
    Original request: {state['user_request']}
    Generated content: {state['generated_content']}
    
    Please review this content and respond with:
    1. Your feedback (2-3 sentences)
    2. APPROVED or NEEDS_WORK
    """
    
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=human_prompt)
    ]
    response = llm.invoke(messages)
    is_approved = "APPROVED" in response.content.upper()
    print(f"✅ Review complete! Approved: {is_approved}")
#    issues =[]
#    if "[]" not in response.content:
#        # Extract issues from response (you might want to use JSON parsing here)
#        lines = response.content.strip().split('\n')
#        for line in lines:
#            if line.strip() and not line.startswith('#'):
#                issues.append(line.strip())
    return {
        **state,
        "review_feedback": response.content,
        "is_approved": is_approved
       }

def create_workflow():
    """
    This builds our workflow graph:
    user_input → generator → reviewer → end
    """
    workflow = StateGraph(TerraformWorkflowState)
    workflow.add_node("generator", terraform_generator)
    workflow.add_node("reviewer", security_reviewer)
    workflow.set_entry_point("generator")
    workflow.add_edge("generator", "reviewer")
    workflow.add_edge("reviewer", END)
    return workflow.compile()

app = create_workflow()
print("Simple workflow created")

def run_simple_workflow(user_request: str):
    print(f"🚀 Starting workflow for: '{user_request}'")
    print("=" * 50)
    initial_state = {
        "user_request": user_request,
        "generated_content": "",
        "review_feedback": "",
        "is_approved": False
    }
    final_state = app.invoke(initial_state)
    print("\n" + "=" * 50)
    print("🎉 WORKFLOW COMPLETE!")
    print("=" * 50)
    
    print(f"\n📝 Request: {final_state['user_request']}")
    print(f"\n🤖 Generated Content:\n{final_state['generated_content']}")
    print(f"\n🔍 Review Feedback:\n{final_state['review_feedback']}")
    print(f"\n✅ Final Status: {'APPROVED' if final_state['is_approved'] else 'NEEDS WORK'}")
    
    return final_state

result = run_simple_workflow("An S3 bucket in AWS")
print(result)