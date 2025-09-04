#!/usr/bin/env python
import sys
import warnings

from datetime import datetime

from terraform_crew.crew import TerraformCrew

from dotenv import load_dotenv
load_dotenv()




warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

# This main file is intended to be a way for you to run your
# crew locally, so refrain from adding unnecessary logic into this file.
# Replace with inputs you want to test with, it will automatically
# interpolate any tasks and agents information

def run():
    """
    Run the crew.
    """
    print("I am in main")
    inputs= {
    'resource_type': 'S3 bucket',
    'region': 'us-west-2'
 #   'security_requirements': 'The bucket should not be public',
 #   'specs': 'No lifecyle rules'
    }

    #inputs = {
    #    'topic': 'AI LLMs',
    #    'current_year': str(datetime.now().year)
    #}
    
    try:
        TerraformCrew().crew().kickoff(inputs=inputs)
        #print(f"Final result: {result}")
    except Exception as e:
        raise Exception(f"An error occurred while running the crew: {e}")