"""
MarkConvert - FastAPI backend
Wraps Microsoft's MarkItDown library to convert uploaded documents
(PDF, DOCX, PPTX, XLSX, images, etc.) into Markdown.

Run locally:
    pip install -r requirements.txt
    uvicorn main:app --reload --port 8000

Then open frontend/index.html in your browser (it calls http://localhost:8000).
"""

import io
import tempfile
import os
from pathlib import Path

from pydantic import BaseModel
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from markitdown import MarkItDown

import ai_service

app = FastAPI(
    title="MarkConvert API",
    description="Convert PDF / DOCX / PPTX / XLSX / Images to Markdown using MarkItDown",
    version="1.0.0",
)

# Allow the frontend (running from file:// or localhost) to call this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

md_converter = MarkItDown()

ALLOWED_EXTENSIONS = {
    ".pdf", ".docx", ".doc", ".pptx", ".ppt", ".xlsx", ".xls",
    ".csv", ".txt", ".html", ".htm", ".json", ".xml",
    ".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp",
    ".mp3", ".wav", ".zip",
}

MAX_FILE_SIZE_MB = 25


@app.get("/")
def root():
    return {"status": "ok", "message": "MarkConvert API is running. POST a file to /convert"}


@app.post("/convert")
async def convert_file(file: UploadFile = File(...)):
    ext = Path(file.filename or "").suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'. Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}",
        )

    contents = await file.read()
    size_mb = len(contents) / (1024 * 1024)
    if size_mb > MAX_FILE_SIZE_MB:
        raise HTTPException(
            status_code=400,
            detail=f"File too large ({size_mb:.1f} MB). Max allowed is {MAX_FILE_SIZE_MB} MB.",
        )

    # MarkItDown needs a real file path for most converters, so we write
    # the upload to a temp file with the original extension preserved.
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
            tmp.write(contents)
            tmp_path = tmp.name

        result = md_converter.convert(tmp_path)
        markdown_text = result.text_content

        return JSONResponse(
            {
                "filename": file.filename,
                "markdown": markdown_text,
                "char_count": len(markdown_text),
                "word_count": len(markdown_text.split()),
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Conversion failed: {str(e)}")
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)


class AIGenerateRequest(BaseModel):
    markdown: str
    mode: str  # summary | questions | flashcards | mcq | notes


@app.post("/ai-generate")
async def ai_generate(req: AIGenerateRequest):
    if req.mode not in ai_service.VALID_MODES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid mode '{req.mode}'. Must be one of {sorted(ai_service.VALID_MODES)}",
        )
    if not req.markdown.strip():
        raise HTTPException(status_code=400, detail="No markdown content provided.")

    try:
        result = ai_service.generate(req.mode, req.markdown)
        return JSONResponse(result)
    except RuntimeError as e:
        # missing API key or bad model output
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI generation failed: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
