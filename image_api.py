from fastapi import FastAPI, File, UploadFile
import cloudinary
import cloudinary.uploader
import cloudinary.api
from fastapi.responses import JSONResponse
import uvicorn
from fastapi.middleware.cors import CORSMiddleware

# Cloudinary configuration
cloudinary.config(
    cloud_name="db7ffe9ur",
    api_key="285741723997898",
    api_secret="6GDEEHS13DjC-twoVw0rz_kqYQM",
    secure=True,
)

app = FastAPI()

origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "*",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,  # List of allowed origins
    allow_credentials=True,
    allow_methods=["*"],  # GET, POST, etc.
    allow_headers=["*"],  # Allow headers
)


# ===== Upload an image =====
@app.post("/upload")
async def upload_image(file: UploadFile = File(...)):
    try:
        upload_result = cloudinary.uploader.upload(file.file, public_id=file.filename)
        return JSONResponse(
            {
                "message": "Upload successful",
                "url": upload_result["secure_url"],
                "public_id": upload_result["public_id"],
            }
        )
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)


# ===== List all uploaded images =====
@app.get("/images")
async def list_images():
    try:
        result = cloudinary.api.resources(type="upload", max_results=10)
        images = [
            {
                "public_id": item["public_id"],
                "url": item["secure_url"],
                "format": item["format"],
                "created_at": item["created_at"],
            }
            for item in result.get("resources", [])
        ]
        return {"count": len(images), "images": images}
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)


# ===== Get single image by public_id =====
@app.get("/images/{public_id}")
async def get_image(public_id: str):
    try:
        result = cloudinary.api.resource(public_id)
        return {
            "public_id": result["public_id"],
            "url": result["secure_url"],
            "width": result["width"],
            "height": result["height"],
            "format": result["format"],
            "created_at": result["created_at"],
        }
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=404)


if __name__ == "__main__":
    uvicorn.run("image_api:app", host="0.0.0.0", port=8000, reload=True)
