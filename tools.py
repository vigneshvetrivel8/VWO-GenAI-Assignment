import os
from dotenv import load_dotenv
# from crewai_tools import tools
# from crewai import tool
from crewai.tools import tool
from llama_index.core import SimpleDirectoryReader

load_dotenv()

@tool("Financial Document Reader Tool")
def read_financial_document(path: str = 'data/sample.pdf') -> str:
    """
    Reads and returns the content of a financial document from a given PDF file path.

    Args:
        path (str): The local file path to the PDF document.
    
    Returns:
        str: The full text content of the financial document.
    """
    if not os.path.exists(path):
        return f"Error: The file at path '{path}' was not found."
    
    try:
        # Using LlamaIndex to load the document
        docs = SimpleDirectoryReader(input_files=[path]).load_data()
        
        full_report = ""
        for doc in docs:
            # Clean and format the financial document data
            content = doc.text.strip()
            # Remove excessive newlines
            while "\n\n" in content:
                content = content.replace("\n\n", "\n")
            full_report += content + "\n\n" # Add space between pages
            
        return full_report
    except Exception as e:
        return f"Error reading the PDF document: {e}"

# Note: The following tools are placeholders as in the original file.
# For a complete application, you would need to implement the analysis logic.

@tool("Investment Analysis Tool")
def analyze_investment(financial_document_data: str) -> str:
    """
    Analyzes financial data to provide investment insights.
    This is currently a placeholder and needs full implementation.
    """
    # TODO: Implement actual investment analysis logic here.
    # For now, it returns a placeholder message.
    return "Investment analysis functionality needs to be implemented. Based on the provided data, a full analysis would follow."

@tool("Risk Assessment Tool")
def assess_risk(financial_document_data: str) -> str:
    """
    Assesses financial risks based on the document data.
    This is currently a placeholder and needs full implementation.
    """
    # TODO: Implement actual risk assessment logic here.
    # For now, it returns a placeholder message.
    return "Risk assessment functionality needs to be implemented. Based on the provided data, a full risk assessment would follow."