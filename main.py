import os
import base64
import fitz  # PyMuPDF
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from dotenv import load_dotenv

load_dotenv()
app = FastAPI()

# Robust CORS Setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Development-kku mattum
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition"]
)

# Ensure uploads directory exists
UPLOAD_DIR = "uploads"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

@app.get("/")
async def root():
    return {"status": "online", "message": "PDF Signer Backend is Running!"}

@app.post("/sign-pdf")
async def sign_pdf(
    pdf: UploadFile = File(...), 
    signature_img: str = Form(...), 
    x: float = Form(...), 
    y: float = Form(...)
):
    try:
        temp_pdf = "temp_input.pdf"
        output_path = os.path.join(UPLOAD_DIR, f"signed_{pdf.filename}")
        
        # Save uploaded PDF
        with open(temp_pdf, "wb") as f:
            f.write(await pdf.read())
            
        doc = fitz.open(temp_pdf)
        page = doc[0] # First page
        
        # Decode Base64 Image
        header, encoded = signature_img.split(",", 1)
        sig_data = base64.b64decode(encoded)
        sig_temp_img = "temp_sig.png"
        
        with open(sig_temp_img, "wb") as f:
            f.write(sig_data)
            
        # Insert Image (Adjusting size to 150x70)
        # Rect(x1, y1, x2, y2)
        page.insert_image(fitz.Rect(x, y, x + 150, y + 70), filename=sig_temp_img)
        
        doc.save(output_path)
        doc.close()
        
        # Cleanup temp files
        if os.path.exists(temp_pdf): os.remove(temp_pdf)
        if os.path.exists(sig_temp_img): os.remove(sig_temp_img)
        
        return FileResponse(
            output_path, 
            media_type="application/pdf", 
            filename=f"signed_{pdf.filename}"
        )
    except Exception as e:
        print(f"Backend Error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))