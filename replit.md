# FashNova AI - Project Memory

## Project Overview
FashNova AI is a sophisticated Fashion GPT platform with comprehensive Azure integration for AI-powered fashion image analysis and intelligent conversations.

## Recent Changes (November 12, 2025)

### Initial Build
- Created complete full-stack application with FastAPI backend and vanilla JavaScript frontend
- Implemented all Azure service integrations (OpenAI, Blob Storage, AI Search, Computer Vision)
- Built smart query routing system to optimize costs between GPT-4 and GPT-4 Vision
- Designed elegant UI matching provided screenshots with beige/gold color scheme
- Fixed critical bug in AzureVisionService SDK usage (proper attribute access for tags/objects)

## Architecture Decisions

### Backend Services
1. **Lazy Loading**: Azure services only initialize when credentials are provided
2. **Graceful Degradation**: Application runs and shows helpful error messages when Azure not configured
3. **Cost Optimization**: Smart routing uses GPT-4 (text) for 90% of queries, GPT-4 Vision only for complex analysis
4. **Security First**: Private blob containers with SAS tokens, no public access

### Query Routing Logic
Vision-triggering keywords: compare, which is better, analyze in detail, styling advice, outfit combination, fashion critique, quality assessment

### Image Processing Pipeline
1. Upload to blob storage (optimized, max 2MB)
2. Generate 3 thumbnails (200x200, 400x400, 800x800)
3. Azure Vision analysis (tags, colors, description)
4. Generate embeddings (Ada-002)
5. Index in Azure AI Search (vector + keyword hybrid search)

## Technology Stack

### Backend
- Python 3.11+ with FastAPI
- Azure SDKs: openai, azure-storage-blob, azure-search-documents, azure-ai-vision-imageanalysis
- Pillow for image processing
- Pydantic for validation
- Uvicorn ASGI server

### Frontend
- Vanilla JavaScript (no frameworks)
- CSS Grid for responsive layouts
- Playfair Display (serif) for headings
- Inter (sans-serif) for body text
- Fetch API for backend communication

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
All Azure credentials should be added to `.env` file (see `.env.example` for template):
- Azure OpenAI (endpoint, key, deployments)
- Azure Blob Storage (connection string, account name/key)
- Azure AI Search (endpoint, admin key)
- Azure Computer Vision (endpoint, key)

## Deployment Notes
- Server runs on port 5000
- Frontend served via FastAPI StaticFiles
- CORS configured for all origins (adjust for production)
- Health check endpoint at `/api/health`
