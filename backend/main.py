from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from config import settings
from models.schemas import (
    FashionQueryRequest,
    FashionQueryResponse,
    ImageUploadResponse,
    HealthResponse,
    BulkUploadResponse,
    BulkImageUploadResult
)
from services.azure_storage import AzureStorageService
from services.azure_vision import AzureVisionService
from services.azure_search import AzureSearchService
from services.azure_openai import AzureOpenAIService
from services.fashion_gpt import FashionGPTService
from typing import List
from datetime import datetime, timezone
import logging
import os
import asyncio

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

def check_azure_config():
    """Check if Azure services are configured"""
    required_vars = [
        'AZURE_OPENAI_ENDPOINT', 'AZURE_OPENAI_KEY',
        'AZURE_STORAGE_CONNECTION_STRING', 'AZURE_STORAGE_ACCOUNT_NAME', 'AZURE_STORAGE_ACCOUNT_KEY',
        'AZURE_SEARCH_ENDPOINT', 'AZURE_SEARCH_ADMIN_KEY'
    ]
    missing = [var for var in required_vars if not getattr(settings, var, None)]
    return len(missing) == 0, missing

azure_configured, missing_vars = check_azure_config()

storage_service = None
vision_service = None
search_service = None
openai_service = None
fashion_gpt_service = None

if azure_configured:
    try:
        storage_service = AzureStorageService()
        vision_service = AzureVisionService()
        search_service = AzureSearchService()
        openai_service = AzureOpenAIService()
        fashion_gpt_service = FashionGPTService()
        logger.info("✅ All Azure services initialized successfully")
    except Exception as e:
        logger.error(f"❌ Error initializing Azure services: {str(e)}")
        azure_configured = False
else:
    logger.warning(f"⚠️  Azure services not configured. Missing: {', '.join(missing_vars)}")
    logger.warning("ℹ️  Please add Azure credentials to .env file to use full functionality")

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
    if not azure_configured:
        raise HTTPException(
            status_code=503,
            detail="Azure services not configured. Please add Azure credentials to .env file."
        )
    
    try:
        if not file.content_type or not file.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        file_data = await file.read()
        
        if len(file_data) > 10 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="Image must be less than 10MB")
        
        image_id, blob_name = storage_service.upload_image(file_data, file.filename)
        
        thumbnail_blobs = storage_service.generate_and_upload_thumbnails(file_data, image_id)
        
        # Generate SAS URL for Azure Function
        sas_url = storage_service.generate_sas_url(blob_name, 'images', expiry_hours=2)
        
        # Call Azure Function for analysis
        analysis = await vision_service.analyze_fashion_image_async(sas_url)
        
        metadata = vision_service.extract_fashion_metadata(analysis, file.filename)
        
        colors_str = ', '.join(analysis['colors']) if analysis['colors'] else 'unknown'
        tags_str = ', '.join(analysis['tags']) if analysis['tags'] else ''
        
        detailed_description = f"{analysis['description']}. Tags: {tags_str}. Colors: {colors_str}"
        
        original_url = storage_service.generate_sas_url(blob_name, 'images', expiry_hours=24)
        
        search_document = {
            "image_id": image_id,
            "image_url": original_url,
            "description": analysis['description'],
            "detailed_description": detailed_description,
            "item_type": metadata['item_type'],
            "category": metadata['category'],
            "colors": colors_str,
            "style": metadata['style'],
            "season": metadata['season'],
            "occasion": metadata['occasion'],
            "material": metadata['material'],
            "brand": metadata['brand'],
            "tags": tags_str,
            "designer_id": designer_id,
            "upload_timestamp": datetime.now(timezone.utc).isoformat(),
            "filename": file.filename,
            "original_blob": blob_name,
            "thumbnail_small": thumbnail_blobs['small'],
            "thumbnail_medium": thumbnail_blobs['medium'],
            "thumbnail_large": thumbnail_blobs['large']
        }
        
        search_service.index_document(search_document)
        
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


@app.post("/api/images/bulk-upload", response_model=BulkUploadResponse)
async def bulk_upload_images(
    files: List[UploadFile] = File(...),
    designer_id: str = Form(default="demo-designer")
):
    """
    Bulk upload and process multiple fashion images asynchronously
    - Uploads all images to blob storage in parallel
    - Generates thumbnails for each
    - Analyzes with Azure Function in parallel
    - Indexes all in Azure Search
    - Returns progress and results
    """
    if not azure_configured:
        raise HTTPException(
            status_code=503,
            detail="Azure services not configured. Please add Azure credentials."
        )
    
    results = []
    successful = 0
    failed = 0
    
    async def process_single_image(file: UploadFile):
        """Process a single image asynchronously"""
        try:
            if not file.content_type or not file.content_type.startswith('image/'):
                return BulkImageUploadResult(
                    filename=file.filename,
                    status="failed",
                    message="File must be an image"
                )
            
            file_data = await file.read()
            
            if len(file_data) > 10 * 1024 * 1024:
                return BulkImageUploadResult(
                    filename=file.filename,
                    status="failed",
                    message="Image must be less than 10MB"
                )
            
            # Upload to blob storage
            image_id, blob_name = storage_service.upload_image(file_data, file.filename)
            logger.info(f"Uploaded {file.filename} with ID {image_id}")
            
            # Generate thumbnails
            thumbnail_blobs = storage_service.generate_and_upload_thumbnails(file_data, image_id)
            
            # Generate SAS URL for Azure Function
            sas_url = storage_service.generate_sas_url(blob_name, 'images', expiry_hours=2)
            
            # Call Azure Function for analysis
            analysis = await vision_service.analyze_fashion_image_async(sas_url)
            logger.info(f"Analysis completed for {file.filename}")
            
            # Extract metadata
            metadata = vision_service.extract_fashion_metadata(analysis, file.filename)
            
            # Prepare data for indexing
            colors_str = ', '.join(analysis['colors']) if analysis['colors'] else 'unknown'
            tags_str = ', '.join(analysis['tags']) if analysis['tags'] else ''
            
            original_url = storage_service.generate_sas_url(blob_name, 'images', expiry_hours=24)
            
            search_document = {
                "image_id": image_id,
                "image_url": original_url,
                "description": analysis['description'],
                "detailed_description": analysis.get('detailed_description', analysis['description']),
                "item_type": metadata['item_type'],
                "category": metadata['category'],
                "colors": colors_str,
                "style": metadata['style'],
                "season": metadata['season'],
                "occasion": metadata['occasion'],
                "material": metadata['material'],
                "brand": metadata['brand'],
                "tags": tags_str,
                "designer_id": designer_id,
                "upload_timestamp": datetime.now(timezone.utc).isoformat(),
                "filename": file.filename,
                "original_blob": blob_name,
                "thumbnail_small": thumbnail_blobs['small'],
                "thumbnail_medium": thumbnail_blobs['medium'],
                "thumbnail_large": thumbnail_blobs['large']
            }
            
            # Index in Azure Search
            search_service.index_document(search_document)
            logger.info(f"Indexed {file.filename} in Azure Search")
            
            # Generate thumbnail URL for response
            thumbnail_url = storage_service.generate_sas_url(
                thumbnail_blobs['medium'], 'thumbnails', expiry_hours=24
            )
            
            return BulkImageUploadResult(
                filename=file.filename,
                image_id=image_id,
                status="success",
                message="Uploaded and analyzed successfully",
                thumbnail_url=thumbnail_url
            )
            
        except Exception as e:
            logger.error(f"Error processing {file.filename}: {str(e)}")
            return BulkImageUploadResult(
                filename=file.filename,
                status="failed",
                message=f"Error: {str(e)}"
            )
    
    # Process all images in parallel
    logger.info(f"Starting bulk upload of {len(files)} images")
    tasks = [process_single_image(file) for file in files]
    results = await asyncio.gather(*tasks)
    
    # Count successes and failures
    for result in results:
        if result.status == "success":
            successful += 1
        else:
            failed += 1
    
    return BulkUploadResponse(
        total=len(files),
        successful=successful,
        failed=failed,
        results=results,
        message=f"Processed {len(files)} images: {successful} successful, {failed} failed"
    )


@app.post("/api/fashion/query", response_model=FashionQueryResponse)
async def fashion_query(request: FashionQueryRequest):
    """
    Query fashion items with AI-powered responses
    - Searches indexed items
    - Routes to GPT-4 or GPT-4 Vision based on query complexity
    - Returns styled answer and relevant images
    """
    if not azure_configured:
        raise HTTPException(
            status_code=503,
            detail="Azure services not configured. Please add Azure credentials to .env file."
        )
    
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
    if not azure_configured:
        raise HTTPException(
            status_code=503,
            detail="Azure services not configured. Please add Azure credentials to .env file."
        )
    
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
    if azure_configured:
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
    else:
        return HealthResponse(
            status="not_configured",
            version="1.0.0",
            services={
                "storage": "not_configured",
                "vision": "not_configured",
                "search": "not_configured",
                "openai": "not_configured",
                "message": f"Missing Azure credentials: {', '.join(missing_vars)}"
            }
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=settings.PORT)
