from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import JSONResponse
import os
import uuid
from worker import process_analysis_task
from database import create_db_and_tables, SessionLocal, AnalysisResult

app = FastAPI(title="Financial Document Analyzer")

@app.on_event("startup")
def on_startup():
    """Create the database and tables when the app starts."""
    create_db_and_tables()

@app.get("/")
async def root():
    """Health check endpoint."""
    return {"message": "Financial Document Analyzer API is running"}

@app.post("/analyze")
async def analyze_document_endpoint(
    file: UploadFile = File(...),
    query: str = Form(default="Analyze this financial document for investment insights and risks.")
):
    """
    Uploads a document for analysis, starts a background job, and returns a task ID.
    """
    db = SessionLocal()
    try:
        # Validate file type
        if file.content_type != 'application/pdf':
            raise HTTPException(status_code=400, detail="Invalid file type. Only PDF files are accepted.")
        
        task_id = str(uuid.uuid4())
        file_id = str(uuid.uuid4())
        file_path = f"data/financial_document_{file_id}.pdf"
        
        # Save uploaded file
        os.makedirs("data", exist_ok=True)
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        # Create a new record in the database
        new_analysis = AnalysisResult(
            id=task_id,
            original_filename=file.filename,
            query=query
        )
        db.add(new_analysis)
        db.commit()

        # Start the background task with Celery
        process_analysis_task.delay(task_id, query.strip(), file_path)

        return JSONResponse(status_code=202, content={
            "message": "Analysis started. Check the status using the task ID.",
            "task_id": task_id
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

@app.get("/results/{task_id}")
async def get_results(task_id: str):
    """Checks the status of a task and returns the result if completed."""
    db = SessionLocal()
    try:
        result = db.query(AnalysisResult).filter(AnalysisResult.id == task_id).first()
        if not result:
            raise HTTPException(status_code=404, detail="Task not found.")
        
        response = {
            "task_id": result.id,
            "status": result.status,
            "query": result.query,
            "filename": result.original_filename,
            "created_at": result.created_at.isoformat()
        }
        
        if result.status == "COMPLETED":
            response["analysis"] = result.analysis_result
        elif result.status == "FAILED":
            response["error"] = result.error_message
            
        return JSONResponse(status_code=200, content=response)
    finally:
        db.close()