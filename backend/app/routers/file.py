import uuid
import os
import schedule
import threading
import time
from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
import pandas as pd 
import PyPDF2
import io
from PIL import Image
import pytesseract

router = APIRouter()
UPLOAD_DIR = "temp_uploads"
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
FILE_EXPIRY_MINUTES = 30

def cleanup_files():
    current_time = time.time()
    for filename in os.listdir(UPLOAD_DIR):
        file_path = os.path.join(UPLOAD_DIR, filename)
        if os.path.exists(file_path):
            # Check if file is older than expiry time
            if current_time - os.path.getmtime(file_path) > FILE_EXPIRY_MINUTES * 60:
                os.remove(file_path)

def start_cleanup_scheduler():
    schedule.every(FILE_EXPIRY_MINUTES).minutes.do(cleanup_files)
    while True:
        schedule.run_pending()
        time.sleep(60)

# Start cleanup thread
cleanup_thread = threading.Thread(target=start_cleanup_scheduler, daemon=True)
cleanup_thread.start()

@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    if not os.path.exists(UPLOAD_DIR):
        os.makedirs(UPLOAD_DIR)
        
    file_size = 0
    content = await file.read()
    file_size = len(content)
    if file_size > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File size exceeds 10MB limit")
    
    file.file.seek(0)
    extension = Path(file.filename).suffix.lower()
    file_id = str(uuid.uuid4())
    new_filename = f"{file_id}{extension}"
    file_path = os.path.join(UPLOAD_DIR, new_filename)
    
    try:
        if extension in ['.csv']:
            df = pd.read_csv(io.StringIO(content.decode()))
            return {"content": df.to_dict(), "type": "csv", "file_id": file_id}
            
        elif extension in ['.xlsx', '.xls']:
            df = pd.read_excel(io.BytesIO(content))
            return {"content": df.to_dict(), "type": "excel", "file_id": file_id}
            
        elif extension == '.pdf':
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(content))
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text()
            return {"content": text, "type": "pdf", "file_id": file_id}
            
        elif extension in ['.txt', '.json']:
            return {"content": content.decode(), "type": "text", "file_id": file_id}
            
        elif extension == '.png':
            image = Image.open(io.BytesIO(content))
            extracted_text = pytesseract.image_to_string(image)
            return {"content": extracted_text, "type": "png", "file_id": file_id}
        
        elif extension in ['.jpg', '.jpeg']:
            image = Image.open(io.BytesIO(content))
            extracted_text = pytesseract.image_to_string(image)
            return {"content": extracted_text, "type": "jpg", "file_id": file_id}
            
        else:
            raise HTTPException(status_code=400, detail="Unsupported file type")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))