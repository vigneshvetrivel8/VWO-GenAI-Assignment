# Financial Document Analyzer

This project is a fully debugged and enhanced version of a multi-agent financial analysis system built with CrewAI. The application provides an API that allows users to upload a financial document (e.g., a quarterly report), ask a question, and receive a comprehensive analysis covering the document's validity, financial health, investment advice, and key risks.

The system has been upgraded from a synchronous, buggy script to a robust, asynchronous application using a Celery and Redis queue to handle concurrent requests and an SQLite database for persistent storage of analysis results.

# Bugs Found and How I Fixed Them

# Critical Dependency Conflicts 
**Problem:** The initial requirements.txt file contained package versions that were incompatible with each other and the core ``` crewai==0.130.0 ``` library. Attempting to install the packages using pip install -r requirements.txt resulted in multiple VersionConflict errors, making the application impossible to run.

**Root Cause:** The dependency versions were not pinned to a known-good state. Over time, updates to libraries or their sub-dependencies created conflicts with the older crewai version.

**Solution:**  
* I resolved this by rebuilding the dependency list from the ground up to ensure a stable and reproducible environment.

* I started with a minimal requirements.txt file, containing only the essential, version-pinned library: crewai==0.130.0.

* I then installed the other necessary packages (like fastapi, celery, sqlalchemy, etc.) without specifying versions, allowing pip to resolve the latest compatible versions for each.

* After thorough testing confirmed that the application was fully functional, I generated a definitive list of all working package versions by running pip freeze.

* Finally, I updated the requirements.txt file with this complete, version-pinned list. This guarantees that anyone setting up the project will have the exact same set of dependencies, eliminating any future conflicts.

# agents.py:

### (1)Incorrect Tool Assignment:

**Before:** The original financial_analyst agent was assigned a tool with an incorrect name (FinancialDocumentTool.read_data_tool), which would cause a NameError or AttributeError because that tool isn't defined.

**After:** Corrected this by assigning the properly imported read_financial_document tool to the agents that need it, ensuring the tool can be called successfully.

### (2)Missing LLM Definition:

**Before:** The code had a placeholder llm = llm, which would raise a NameError because the llm object was never defined.

**After:** Instantiated a specific LLM, BedrockConverse, with the necessary configuration, including the model ARN and a timeout. This makes the LLM connection functional.

### (3)Flawed Delegation Strategy:

**Before:** Multiple agents had allow_delegation=True with no clear manager or hierarchical process defined. This would lead to unpredictable, chaotic behavior and likely cause tool-use errors as agents try to delegate tasks without proper context or structure.

**After:** Logically set allow_delegation=False for most agents, creating a controlled, sequential workflow. Only the financial_analyst retains the ability to delegate, which is a more structured approach where a primary agent can distribute sub-tasks if needed.


# task.py:
### (1)No Task Chaining:

**Before:** The original tasks were completely independent. There was no mechanism to pass the results of one task to the next, making a cohesive analysis impossible.

**After:** Implemented a sequential workflow using the context parameter. For instance, the analysis_task uses ``` context=[verification_task] ```, ensuring it only runs after the verification is complete and has access to its results. This creates a logical flow of information.

### (2)Incorrect Agent Assignment:

**Before:** All tasks were incorrectly assigned to a single agent, the financial_analyst. This is inefficient and illogical, as one agent was responsible for everything from verification to risk assessment.

**After:** Correctly assigned each task to the appropriate specialized agent (e.g., verification_task to the verifier, investment_task to the investment_advisor). This properly utilizes the multi-agent design of the crew.

# tools.py:
### (1)Incorrect Tool Definition
The most critical fix was changing how the tools are defined.

**Before:** The tools were defined as methods inside classes (e.g., FinancialDocumentTool, InvestmentTool). This is not the standard or correct way to create tools in modern versions of CrewAI. This structure would lead to AttributeErrors when trying to assign them to agents.

**After:** Correctly redefined each tool as a standalone function decorated with the @tool decorator. This is the standard, modern syntax that makes the functions discoverable and usable by CrewAI agents.

### (2)Flawed PDF Reading Logic
Replaced a non-functional PDF reader with a robust, working implementation.

**Before:** The read_data_tool was trying to use a Pdf class that was never imported or defined, which would cause a NameError. 

**After:** Replaced the broken code with llama_index.core.SimpleDirectoryReader, a powerful and reliable library for reading various document types. You also added crucial error handling, including a check to see if the file exists and a try...except block to catch any other reading errors.


# main.py:

### (1)Incorrect Data Passing to Crew
**Before:** The kickoff method was called with {'query': query} but did not include the file_path. The tasks inside the crew needed the {file_path} variable, which would have caused a KeyError and prevented the crew from accessing the document.

**After:** Fixed this by passing all necessary inputs to the kickoff method: inputs={'query': query, 'file_path': file_path}. This ensures all tasks have access to the data they need.

### (2)Poor Error Handling and Cleanup
**Before:** The finally block used a bare except: clause, which is bad practice as it can hide important errors during file cleanup.

**After:** Corrected code uses a more specific except OSError as e:, which is the correct way to handle potential file system errors, and you've added logging to report any cleanup issues.

### (3)Unstructured and Unhelpful API Response
**Before:** The API response for the analysis was  "analysis": str(response). This would convert the entire CrewOutput object into a messy, unformatted string, which is not a clean or useful way to return data from an API.

**After:** Our Final version returns "analysis": response.raw, which correctly extracts just the final, clean text output from the crew's execution, providing a professional and usable JSON response.


# Prompt Improvements
In addition to the deterministic bugs, the original codebase suffered from inefficient prompts that were designed to produce unreliable outputs. I performed a complete overhaul of all agent personas and task descriptions to ensure the system produces professional, and genuinely useful financial analysis.

**Problem:** The original agent role, goal, and backstory were written inefficient. Similarly, task descriptions encouraged the AI to "make up investment advice" and "ignore the user's query." This guaranteed a low-quality, and potentially harmful output.

**Solution:** I rewrote every prompt to be specific, professional, and grounded in a real-world context.

This transformation of the prompts is the most critical fix for the overall quality of the final report, guiding the AI to behave like a team of expert analysts rather than unreliable personas.

# Setup and Usage Instructions
Follow these steps to set up the project, run the application, and analyze a financial document.

### 1. Prerequisites
Python 3.10+  
Docker Desktop installed and running.

### 2. Initial Setup
Clone the repository and install the required dependencies.

Bash
```
git clone <repository-url>
cd financial-document-analyzer-debug
pip install -r requirements.txt
```

### 3. Environment Configuration
The application requires API credentials for the Large Language Model.

Create a file named .env in the root of the project directory.

Add your credentials to the .env file. For example, if using AWS Bedrock for Claude:

Code snippet
```
AWS_ACCESS_KEY_ID="AWS_ACCESS_KEY_ID"
AWS_SECRET_ACCESS_KEY="AWS_SECRET_ACCESS_KEY"
AWS_SESSION_TOKEN="AWS_SESSION_TOKEN"
```

### 4. Running the Application
**Step 1:**  
Start the Redis Server (Background Process)

Redis handles the task queue. Run this one-time command in a terminal to start the Redis server in the background using Docker.

Bash
```
docker run -d -p 6379:6379 redis
```
You can verify it's running with docker ps. This terminal can then be closed or used for other commands.

**Step 2:**  
Run the Core Services

You will need two separate terminals running simultaneously for the main application.

**Terminal 1:** Start the Celery Worker

The worker picks up analysis jobs from the queue and processes them.

Bash
```
celery -A worker.celery_app worker --loglevel=info
```
You will see the worker connect to Redis and wait for tasks.

**Terminal 2:** Start the FastAPI Server

This runs the API that you interact with.

Bash
```
uvicorn main:app --reload
```
The server will be available at http://127.0.0.1:8000.

### 5. How to Use the API
**Step 1:** 
Analyze a Document

Navigate to the interactive API documentation at http://127.0.0.1:8000/docs.

Use the ```/analyze``` endpoint to upload a PDF and submit your analysis query.

Upon submission, you will receive a task_id.

**Step 2:** Check the Results

Use the ```/results/{task_id}``` endpoint, replacing {task_id} with the ID you received.

Initially, the status will be IN_PROGRESS, and the response will show a real-time log of the agents' work.

Once the analysis is finished, the status will change to COMPLETED, and the final report will be available in the response.

### 6. Viewing Outputs
The analysis results are stored in two places:

**Database:** All job details and results are saved in the analysis_results.db file. You can view its contents using a tool like DB Browser for SQLite.

**Outputs Folder:** A .txt file containing the final report is saved in the outputs/ directory, named analysis_{task_id}.txt.

### Note:  
The outputs folder contains a few sample analysis files for your reference.