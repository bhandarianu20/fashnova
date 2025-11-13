# FashNova AI - Project Memory

## Project Overview
FashNova AI is a sophisticated Fashion GPT platform with comprehensive Azure integration for AI-powered fashion image analysis and intelligent conversations.

## Recent Changes (November 12, 2025)

### Latest Update: Async Bulk Upload with Custom Azure Function (November 13, 2025)
- **REPLACED** Azure AI Vision SDK with custom Azure Function for comprehensive analysis
- **IMPLEMENTED** async bulk upload processing for parallel image analysis
- **ADDED** detailed comprehensive prompt for extracting all fashion metadata in one call
- **ADDED** loading states and progress tracking in frontend
- **REMOVED** Azure Vision credential requirements (AZURE_VISION_ENDPOINT, AZURE_VISION_KEY)
- **SIMPLIFIED** to only 8 Azure credentials needed (down from 10)
- Index name: "fashion-items"

### Previous Updates
- **REMOVED** GPT-4 Vision deployment - now using only Azure AI Vision for image analysis
- **REMOVED** embeddings/vector search - now using direct keyword/text search only
- **EXPANDED** schema with rich fashion metadata (item_type, category, style, season, occasion, material, brand)
- **ADDED** index migration flag (AZURE_SEARCH_RECREATE_INDEX) for controlled schema updates

### Initial Build
- Created complete full-stack application with FastAPI backend and vanilla JavaScript frontend
- Implemented all Azure service integrations (OpenAI, Blob Storage, AI Search, Computer Vision)
- Built smart query routing system to optimize costs between GPT-4 and GPT-4 Vision
- Designed elegant UI matching provided screenshots with beige/gold color scheme
- Fixed critical bug in AzureVisionService SDK usage (proper attribute access for tags/objects)

## Architecture Decisions

### Backend Services
1. **Direct Data Ingestion**: Simple keyword/text search without embeddings (cost-effective and simpler)
2. **Lazy Loading**: Azure services only initialize when credentials are provided
3. **Graceful Degradation**: Application runs and shows helpful error messages when Azure not configured
4. **Azure AI Vision Only**: Uses Azure Computer Vision for all image analysis, GPT-4 (text) for conversations
5. **Security First**: Private blob containers with SAS tokens, no public access

### Image Processing Pipeline
1. Upload to blob storage (optimized, max 2MB)
2. Generate 3 thumbnails (200x200, 400x400, 800x800)
3. Azure Vision analysis (tags, colors, description)
4. Extract rich metadata (item_type, category, style, season, occasion, material)
5. Index in Azure AI Search (keyword/text search with facets)

## Technology Stack

### Backend
- Python 3.11+ with FastAPI
- Azure SDKs: openai, azure-storage-blob, azure-search-documents, azure-ai-vision-imageanalysis
- Pillow for image processing
- Pydantic for validation
- Uvicorn ASGI server
- **NO embeddings** - direct keyword/text search only

### Frontend
- Vanilla JavaScript (no frameworks)
- CSS Grid for responsive layouts
- Playfair Display (serif) for headings
- Inter (sans-serif) for body text
- Fetch API for backend communication

## Azure AI Search Schema
Rich fashion metadata with searchable and filterable fields:
- **Core**: image_id, image_url, description, detailed_description
- **Metadata**: item_type, category, style, season, occasion, material, brand
- **Analysis**: tags (comma-separated), colors (comma-separated)
- **System**: designer_id, upload_timestamp, filename
- **Storage**: original_blob, thumbnail_small, thumbnail_medium, thumbnail_large
- **All text fields**: Searchable with keyword matching
- **Metadata fields**: Filterable and facetable for advanced queries

## User Preferences
- Clean, production-ready code with comprehensive error handling
- Detailed comments explaining complex logic
- Matching exact UI specifications from screenshots
- Security-conscious implementation (SAS tokens, private containers)

## File Structure
```
├── backend/
│   ├── main.py (FastAPI app + endpoints)
│   ├── config.py (Settings management)
│   ├── models/schemas.py (Pydantic models)
│   ├── services/ (Azure service integrations)
│   └── utils/ (Image processing, SAS tokens)
├── frontend/
│   ├── index.html (Main search page)
│   ├── upload.html (Upload page)
│   ├── css/styles.css (All styling)
│   └── js/ (API client, search, upload)
└── README.md (Comprehensive documentation)
```

## Known Issues & Fixes
- ✅ Fixed: AzureVisionService SDK attribute access (was using `.list`, now handles both `.list` and direct iteration)
- ⚠️ Note: Application requires Azure credentials in .env file for full functionality

## Next Steps / Future Enhancements
- Result caching (5-minute cache for common queries)
- User authentication system
- Advanced filtering by color/style/occasion
- Batch upload processing
- PDF export for insights
- Trend analysis dashboard

## Environment Setup
Required Azure credentials (add via Replit Secrets) - **Only 8 credentials needed:**
- **Azure OpenAI**: AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_KEY, AZURE_OPENAI_DEPLOYMENT_NAME (GPT-4 text model)
- **Azure Blob Storage**: AZURE_STORAGE_CONNECTION_STRING, AZURE_STORAGE_ACCOUNT_NAME, AZURE_STORAGE_ACCOUNT_KEY
- **Azure AI Search**: AZURE_SEARCH_ENDPOINT, AZURE_SEARCH_ADMIN_KEY

Note: AZURE_SEARCH_RECREATE_INDEX defaults to False (preserves existing index). Set to True if you need to update the schema.

**Azure Function**: Uses custom endpoint at https://blobdesc.azurewebsites.net/api/analyze-image (no configuration needed)

**No longer needed:** AZURE_OPENAI_EMBEDDING_DEPLOYMENT_NAME, AZURE_OPENAI_VISION_DEPLOYMENT_NAME, AZURE_VISION_ENDPOINT, AZURE_VISION_KEY

## Deployment Notes
- Server runs on port 5000
- Frontend served via FastAPI StaticFiles
- CORS configured for all origins (adjust for production)
- Health check endpoint at `/api/health`
