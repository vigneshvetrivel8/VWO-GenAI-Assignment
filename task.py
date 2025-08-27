from crewai import Task
from agents import verifier, financial_analyst, investment_advisor, risk_assessor
from tools import read_financial_document

# Task to verify the document
verification_task = Task(
    description="Verify that the document located at {file_path} is a legitimate financial report. "
                "Read the document's first page or introduction to confirm its nature. "
                "If it is not a financial document, stop the process immediately.",
    expected_output="A confirmation that the document is a financial report, or an error message if it is not.",
    agent=verifier,
    tools=[read_financial_document]
)

# Creating a task for the financial analyst
analysis_task = Task(
    description="Analyze the financial document at {file_path}. Focus on key financial metrics such as revenue, "
                "net income, gross margins, and cash flow. Provide a summary of the company's financial health "
                "and performance for the latest quarter (Q2 2025). Address the user's query: {query}",
    expected_output="A detailed, professional analysis of the financial document, highlighting key metrics, "
                    "year-over-year performance, and a summary of the company's financial standing.",
    agent=financial_analyst,
    context=[verification_task],
    tools=[read_financial_document]
)

# Creating an investment analysis task
investment_task = Task(
    description="Based on the financial analysis, provide concrete investment recommendations. "
                "Suggest whether to buy, hold, or sell the company's stock. "
                "Justify your recommendations with data from the financial report.",
    expected_output="Actionable investment advice (Buy, Hold, or Sell) with clear justifications referencing the financial analysis. "
                    "Include a potential price target or outlook.",
    agent=investment_advisor,
    context=[analysis_task]
)

# Creating a risk assessment task
risk_assessment_task = Task(
    description="Identify and assess the key risks mentioned or implied in the financial document. "
                "Consider market risks, operational challenges, and any forward-looking statements about uncertainty. "
                "Summarize the most significant risks investors should be aware of.",
    expected_output="A concise summary of the top 3-5 risks facing the company, categorized as market, operational, or financial risks, "
                    "supported by evidence from the document.",
    agent=risk_assessor,
    context=[analysis_task]
)