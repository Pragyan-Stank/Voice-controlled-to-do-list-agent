import os
import tempfile
import logging
from fastapi import APIRouter, UploadFile, File, Depends
from sqlalchemy.orm import Session
from .. import models, schemas, database
from ..services.transcription import transcribe_audio
from ..services.parsing import parse_intent

router = APIRouter(prefix="/voice", tags=["voice"])
logger = logging.getLogger(__name__)

@router.post("/", response_model=schemas.VoiceResponse)
async def process_voice_command(
    file: UploadFile = File(...),
    db: Session = Depends(database.get_db)
):
    # 1. Save uploaded file temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_file:
        temp_file.write(await file.read())
        temp_path = temp_file.name

    try:
        # 2. Transcribe
        transcription, confidence = await transcribe_audio(temp_path)
        logger.info(f"Transcription: {transcription}")

        # 3. Parse Intent
        intent, params, log = parse_intent(transcription)
        logger.info(f"Parsed Intent: {intent}, Params: {params}")

        # 4. Execute CRUD
        execution_result = "Intent unknown"
        if intent == "add":
            new_task = models.Task(title=params['title'])
            db.add(new_task)
            db.commit()
            db.refresh(new_task)
            execution_result = f"Added task: '{params['title']}' with ID: {new_task.id}"
        
        elif intent == "mark_done":
            task_id = params['id']
            db_task = db.query(models.Task).filter(models.Task.id == task_id).first()
            if db_task:
                db_task.status = "done"
                db.commit()
                execution_result = f"Marked task {task_id} as DONE"
            else:
                execution_result = f"Error: Task with ID {task_id} not found"
        
        elif intent == "delete":
            task_id = params['id']
            db_task = db.query(models.Task).filter(models.Task.id == task_id).first()
            if db_task:
                db.delete(db_task)
                db.commit()
                execution_result = f"Deleted task {task_id}"
            else:
                execution_result = f"Error: Task with ID {task_id} not found"
        
        else:
            execution_result = f"Sorry, I couldn't understand that command: {transcription}"

        return schemas.VoiceResponse(
            transcription=transcription,
            confidence=confidence,
            parsed_intent=intent,
            execution_result=execution_result,
            log=f"{log} -> {execution_result}"
        )

    finally:
        # Clean up temp file
        if os.path.exists(temp_path):
            os.remove(temp_path)
