from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from backend.config import settings
from backend.models.schemas import (
    FashionQueryRequest,
    FashionQueryResponse,
    ImageUploadResponse,
    HealthResponse
)
from backend.services.azure_storage import AzureStorageService
from backend.services.azure_vision import AzureVisionService
from backend.services.azure_search import AzureSearchService
from backend.services.azure_openai import AzureOpenAIService
from backend.services.fashion_gpt import FashionGPTService
from typing import List
from datetime import datetime
import logging
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="FashNova AI", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

storage_service = AzureStorageService()
vision_service = AzureVisionService()
search_service = AzureSearchService()
openai_service = AzureOpenAIService()
fashion_gpt_service = FashionGPTService()

frontend_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
app.mount("/static", StaticFiles(directory=frontend_path), name="static")


@app.get("/")
async def root():
    """Serve the main page"""
    return FileResponse(os.path.join(frontend_path, "index.html"))


@app.get("/upload")
async def upload_page():
    """Serve the upload page"""
    return FileResponse(os.path.join(frontend_path, "upload.html"))


@app.post("/api/images/upload", response_model=ImageUploadResponse)
async def upload_image(
    file: UploadFile = File(...),
    designer_id: str = Form(default="demo-designer")
):
    """
    Upload and process a fashion image
    - Uploads to blob storage
    - Generates thumbnails
    - Analyzes with Azure Vision
    - Indexes in Azure Search
    """
    try:
        if not file.content_type or not file.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        file_data = await file.read()
        
        if len(file_data) > 10 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="Image must be less than 10MB")
        
        image_id, blob_name = storage_service.upload_image(file_data, file.filename)
        
        thumbnail_blobs = storage_service.generate_and_upload_thumbnails(file_data, image_id)
        
        analysis = vision_service.analyze_fashion_image(file_data)
        
        embedding = openai_service.generate_embedding(
            f"{analysis['description']} {' '.join(analysis['tags'])} {' '.join(analysis['colors'])}"
        )
        
        search_document = {
            "image_id": image_id,
            "description": analysis['description'],
            "tags": analysis['tags'],
            "colors": analysis['colors'],
            "designer_id": designer_id,
            "upload_date": datetime.utcnow().isoformat(),
            "original_blob": blob_name,
            "thumbnail_small": thumbnail_blobs['small'],
            "thumbnail_medium": thumbnail_blobs['medium'],
            "thumbnail_large": thumbnail_blobs['large'],
            "embedding": embedding
        }
        
        search_service.index_document(search_document)
        
        original_url = storage_service.generate_sas_url(blob_name, 'images', expiry_hours=24)
        thumbnail_urls = {
            size: storage_service.generate_sas_url(blob, 'thumbnails', expiry_hours=24)
            for size, blob in thumbnail_blobs.items()
        }
        
        return ImageUploadResponse(
            image_id=image_id,
            original_url=original_url,
            thumbnail_urls=thumbnail_urls,
            analysis=analysis,
            message="Image uploaded and processed successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading image: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to upload image: {str(e)}")


@app.post("/api/fashion/query", response_model=FashionQueryResponse)
async def fashion_query(request: FashionQueryRequest):
    """
    Query fashion items with AI-powered responses
    - Searches indexed items
    - Routes to GPT-4 or GPT-4 Vision based on query complexity
    - Returns styled answer and relevant images
    """
    try:
        result = fashion_gpt_service.query(request.query, request.designer_id)
        
        return FashionQueryResponse(
            answer=result['answer'],
            images=result['images'],
            tokens_used=result.get('tokens_used', 0),
            query_type=result.get('query_type', 'text')
        )
        
    except Exception as e:
        logger.error(f"Error processing query: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to process query: {str(e)}")


@app.delete("/api/images/{image_id}")
async def delete_image(image_id: str):
    """Delete an image and its associated data"""
    try:
        search_service.delete_document(image_id)
        
        storage_service.delete_blob(f"{image_id}.jpg", "images")
        
        for size in ["small", "medium", "large"]:
            storage_service.delete_blob(f"{image_id}_{size}.jpg", "thumbnails")
        
        return {"message": "Image deleted successfully", "image_id": image_id}
        
    except Exception as e:
        logger.error(f"Error deleting image: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to delete image: {str(e)}")


@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        services={
            "storage": "connected",
            "vision": "connected",
            "search": "connected",
            "openai": "connected"
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=settings.PORT)
