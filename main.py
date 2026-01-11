from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from processor import process_image

app = FastAPI()

# Allow the frontend to talk to the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/fix-photo")
async def fix_photo(
    file: UploadFile = File(...),
    exam: str = Form(...),
    mode: str = Form("photo"),
    name_text: str | None = Form(None),
    date_text: str | None = Form(None),
):
    # Read the uploaded file
    image_data = await file.read()
    
    # Process it
    try:
        processed_image = process_image(
            image_data,
            exam,
            mode=mode,
            name_text=name_text,
            date_text=date_text,
        )
        
        # Return the image as a download
        return Response(content=processed_image, media_type="image/jpeg")
    except Exception as e:
        return {"error": str(e)}


class Feedback(BaseModel):
    name: str | None = None
    email: str | None = None
    exam_request: str
    message: str | None = None


@app.post("/feedback")
async def submit_feedback(data: Feedback):
    # For v1.0 we simply log feedback on the server side.
    print("[ExamFix Feedback]", data.dict())
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    # Run the server on port 8000
    uvicorn.run(app, host="0.0.0.0", port=8000)