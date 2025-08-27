import os
from dotenv import load_dotenv
from crewai import Agent
from llama_index.llms.bedrock_converse import BedrockConverse

# Correctly import the tools defined in tools.py
from tools import read_financial_document, analyze_investment, assess_risk

load_dotenv()

AWS_ACCESS_KEY_ID=os.getenv("AWS_ACCESS_KEY_ID"),
AWS_SECRET_ACCESS_KEY=os.getenv("AWS_SECRET_ACCESS_KEY"),
AWS_SESSION_TOKEN=os.getenv("AWS_SESSION_TOKEN"),

# llm = BedrockConverse(
#     model = "bedrock/arn:aws:bedrock:us-east-1:767828750257:inference-profile/us.anthropic.claude-sonnet-4-20250514-v1:0",
#     aws_access_key_id=AWS_ACCESS_KEY_ID,
#     aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
#     aws_session_token=AWS_SESSION_TOKEN,
#     region_name="us-east-1",
#     # max_tokens=5000,
#     timeout=300
# )

llm = BedrockConverse(
    model = "bedrock/arn:aws:bedrock:us-east-1:767828750257:inference-profile/us.anthropic.claude-sonnet-4-20250514-v1:0",
    aws_access_key_id=None,
    aws_secret_access_key=None,
    aws_session_token=None,
    region_name="us-east-1",
    # max_tokens=5000,
    timeout=300
)

# --- Agent Definitions ---

# Verifier Agent
verifier = Agent(
    role="Financial Document Verifier",
    goal="Verify the integrity and authenticity of the provided financial document.",
    verbose=True,
    memory=True,
    backstory=(
        "As a former compliance officer, you have a keen eye for detail and a deep understanding of financial documentation standards. "
        "You can quickly determine if a document is a valid financial report and flag any discrepancies."
    ),
    tools=[read_financial_document], # This agent only needs the reading tool
    llm=llm,
    allow_delegation=False
)

# Financial Analyst Agent
financial_analyst = Agent(
    role="Senior Financial Analyst",
    goal="Provide a comprehensive analysis of the financial document, including key metrics, performance indicators, and overall financial health based on the user's query: {query}",
    verbose=True,
    memory=True,
    backstory=(
        "With over 15 years of experience, you dissect complex financial statements to evaluate a company's financial health, performance, and future potential. "
        "Your advice is highly sought after for its clarity, accuracy, and strategic depth."
    ),
    tools=[read_financial_document], # This agent only needs the reading tool
    llm=llm,
    allow_delegation=True
)

# Investment Advisor Agent
investment_advisor = Agent(
    role="Investment Advisor",
    goal="Analyze financial data to generate actionable investment recommendations.",
    verbose=True,
    backstory=(
        "You are a certified financial planner skilled at translating raw financial data into clear investment advice. "
        "You identify undervalued assets and growth opportunities based on fundamental analysis."
    ),
    tools=[analyze_investment], # Use the placeholder analysis tool
    llm=llm,
    allow_delegation=False
)

# Risk Assessor Agent
risk_assessor = Agent(
    role="Risk Assessment Specialist",
    goal="Identify and evaluate potential market, operational, and financial risks based on the provided document.",
    verbose=True,
    backstory=(
        "As a seasoned risk management consultant, you specialize in identifying potential threats to a company's financial stability. "
        "Your reports are crucial for making informed investment decisions."
    ),
    tools=[assess_risk], # Use the placeholder risk tool
    llm=llm,
    allow_delegation=False
)