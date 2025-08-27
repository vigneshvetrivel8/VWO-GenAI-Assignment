# File: worker.py
from celery import Celery
from crewai import Crew, Process
from agents import verifier, financial_analyst, investment_advisor, risk_assessor
from task import verification_task, analysis_task, investment_task, risk_assessment_task
from database import SessionLocal, AnalysisResult
import os
import uuid # Import uuid to generate a unique filename

# Configure Celery
celery_app = Celery('tasks', broker='redis://localhost:6379/0', backend='redis://localhost:6379/0')

def run_crew(query: str, file_path: str):
    """The original function to run the crew."""
    financial_crew = Crew(
        agents=[verifier, financial_analyst, investment_advisor, risk_assessor],
        tasks=[verification_task, analysis_task, investment_task, risk_assessment_task],
        process=Process.sequential,
        verbose=True
    )
    result = financial_crew.kickoff(inputs={'query': query, 'file_path': file_path})
    return result

@celery_app.task(name="process_analysis_task")
def process_analysis_task(task_id: str, query: str, file_path: str):
    """Celery task to run the crew analysis and save results to DB and file."""
    db = SessionLocal()
    try:
        # Update status to IN_PROGRESS
        db.query(AnalysisResult).filter(AnalysisResult.id == task_id).update({"status": "IN_PROGRESS"})
        db.commit()
        
        # Run the crew
        result = run_crew(query, file_path)
        
        # ********************************************************************
        # ADD THIS BLOCK TO SAVE THE RESULT TO THE OUTPUTS FOLDER
        output_dir = "outputs"
        os.makedirs(output_dir, exist_ok=True)
        # Use the task_id for a unique and predictable filename
        output_file_path = os.path.join(output_dir, f"analysis_{task_id}.txt")

        with open(output_file_path, "w") as f:
            f.write(result.raw)
        # ********************************************************************
        
        # Update the database with the result
        db.query(AnalysisResult).filter(AnalysisResult.id == task_id).update({
            "status": "COMPLETED",
            "analysis_result": result.raw
        })
        db.commit()
        
    except Exception as e:
        # If an error occurs, save the error message
        db.query(AnalysisResult).filter(AnalysisResult.id == task_id).update({
            "status": "FAILED",
            "error_message": str(e)
        })
        db.commit()
        
    finally:
        # Clean up the temporary file
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except OSError as e:
                print(f"Error removing file {file_path}: {e}")
        db.close()