# FashNova AI - Fashion GPT Platform

A sophisticated AI-powered fashion platform that allows designers to upload fashion images and have intelligent conversations about their collection using Azure's cutting-edge AI services.

![FashNova AI](attached_assets/Screenshot%202025-11-12%20131606_1762937375648.png)

## 🌟 Features

### Core Capabilities
- **Intelligent Image Analysis**: Automatically extracts fashion descriptions, tags, colors, and style attributes using Azure Computer Vision
- **Smart Search**: Hybrid vector + keyword search powered by Azure AI Search with text embeddings
- **AI Fashion Assistant**: Context-aware responses using GPT-4 and GPT-4 Vision
- **Cost-Optimized Routing**: Automatically selects between GPT-4 (text) and GPT-4 Vision based on query complexity
- **Secure Image Storage**: Private Azure Blob Storage with SAS token-based access control
- **Multi-Resolution Thumbnails**: Automatic generation of 3 thumbnail sizes (200x200, 400x400, 800x800)

### User Experience
- **Elegant UI**: Beautiful beige/gold design with Playfair Display typography
- **Drag & Drop Upload**: Intuitive image upload interface
- **Real-time Processing**: Live feedback during image analysis and indexing
- **Responsive Design**: Works seamlessly on desktop and mobile devices
- **Smart Styling Tips**: AI-generated fashion advice with occasion recommendations

## 🏗️ Architecture

### Technology Stack

**Backend:**
- Python 3.11+ with FastAPI
- Azure OpenAI (GPT-4, GPT-4 Vision, Ada Embeddings)
- Azure Blob Storage
- Azure AI Search (Vector Search)
- Azure Computer Vision
- Uvicorn ASGI Server

**Frontend:**
- HTML5, CSS3, Vanilla JavaScript
- Google Fonts (Playfair Display, Inter)
- Responsive CSS Grid
- Fetch API for backend communication

### Project Structure

```
fashnova-ai/
├── backend/
│   ├── main.py                    # FastAPI application & API endpoints
│   ├── config.py                  # Configuration management
│   ├── models/
│   │   └── schemas.py             # Pydantic data models
│   ├── services/
│   │   ├── azure_storage.py       # Blob storage operations
│   │   ├── azure_vision.py        # Image analysis
│   │   ├── azure_search.py        # Vector search & indexing
│   │   ├── azure_openai.py        # GPT-4 & embeddings
│   │   └── fashion_gpt.py         # Main fashion AI logic
│   ├── utils/
│   │   ├── image_processing.py    # Thumbnail generation
│   │   └── sas_tokens.py          # SAS URL generation
│   └── requirements.txt
├── frontend/
│   ├── index.html                 # Main search page
│   ├── upload.html                # Image upload page
│   ├── css/
│   │   └── styles.css             # All styling
│   └── js/
│       ├── api.js                 # API client
│       ├── main.js                # Search functionality
│       └── upload.js              # Upload functionality
├── .env.example                   # Environment template
├── .gitignore
└── README.md
```

## 🚀 Setup Instructions

### Prerequisites

1. **Azure Account**: You need an active Azure subscription
2. **Azure Resources**: Create the following Azure services:
   - Azure OpenAI Service
   - Azure Storage Account
   - Azure AI Search Service
   - Azure Computer Vision Service

### Step 1: Clone and Install

```bash
# Dependencies are already installed in this Replit environment
# If running locally:
pip install -r backend/requirements.txt
```

### Step 2: Configure Azure Services

Create a `.env` file in the root directory (copy from `.env.example`):

```env
# Azure OpenAI
AZURE_OPENAI_ENDPOINT=https://your-openai.openai.azure.com/
AZURE_OPENAI_KEY=your-key-here
AZURE_OPENAI_API_VERSION=2024-02-15-preview
GPT4_DEPLOYMENT_NAME=gpt-4
GPT4_VISION_DEPLOYMENT_NAME=gpt-4-vision
EMBEDDING_DEPLOYMENT_NAME=text-embedding-ada-002

# Azure Blob Storage
AZURE_STORAGE_CONNECTION_STRING=DefaultEndpointsProtocol=https;AccountName=...
AZURE_STORAGE_ACCOUNT_NAME=yourstorageaccount
AZURE_STORAGE_ACCOUNT_KEY=your-key-here

# Azure AI Search
AZURE_SEARCH_ENDPOINT=https://your-search.search.windows.net
AZURE_SEARCH_ADMIN_KEY=your-admin-key
AZURE_SEARCH_INDEX_NAME=fashion-index

# Azure Computer Vision
AZURE_VISION_ENDPOINT=https://your-vision.cognitiveservices.azure.com/
AZURE_VISION_KEY=your-key-here

# Application
ENVIRONMENT=development
PORT=5000
```

### Step 3: Create Azure OpenAI Deployments

In your Azure OpenAI resource, create the following model deployments:

1. **gpt-4**: Standard GPT-4 model for text-based queries
2. **gpt-4-vision**: GPT-4 Vision for image analysis
3. **text-embedding-ada-002**: For generating vector embeddings

### Step 4: Run the Application

The server is already running on Replit. Once you add your Azure credentials to the `.env` file, restart the workflow to enable full functionality.

For local development:
```bash
cd backend
uvicorn main:app --host 0.0.0.0 --port 5000 --reload
```

Access the application at: `http://localhost:5000` (or your Replit URL)

## 📖 Usage Guide

### 1. Upload Fashion Images

1. Navigate to the upload page by clicking "Upload Images"
2. Drag and drop fashion images or click to browse
3. The system will:
   - Upload the image to Azure Blob Storage
   - Generate 3 thumbnail sizes
   - Analyze the image with Azure Computer Vision
   - Create text embeddings
   - Index the item in Azure AI Search

### 2. Query Your Collection

Ask questions about your fashion items:

**Simple queries** (uses GPT-4 text):
- "Show me red jackets"
- "What denim items do I have?"
- "Find casual wear"

**Complex queries** (uses GPT-4 Vision):
- "Compare my denim jackets and recommend the best for business casual"
- "Analyze these items and suggest outfit combinations"
- "Which jacket has better quality and why?"

### 3. Get Styling Advice

The AI provides:
- Detailed descriptions of your items
- Styling tips with bullet points
- Perfect occasion recommendations
- Color and trend analysis
- Outfit combination suggestions

## 🔒 Security Features

- **Private Blob Containers**: All images stored in private containers
- **SAS Tokens**: Time-limited URLs (1-24 hours) for secure image access
- **No Public Access**: Images never publicly accessible
- **API Key Protection**: All Azure credentials stored securely in environment variables
- **CORS Configuration**: Controlled cross-origin access

## 💡 Smart Query Routing

To minimize costs, FashNova AI intelligently routes queries:

### Uses GPT-4 (Text-Only) for:
- Simple searches and filters
- Color/style-based queries
- General fashion questions
- ~90% of queries

### Uses GPT-4 Vision (with images) for:
- Comparisons between items
- Detailed visual analysis
- Quality assessments
- Outfit recommendations
- Keywords: "compare", "analyze in detail", "which is better", "styling advice"

## 🎨 Design System

### Color Palette
- **Primary Background**: `#F5F3F0` (Soft beige)
- **Card Background**: `#FFFFFF` (White)
- **Accent Gold**: `#D4A574`
- **Accent Peach**: `#E6B89C`
- **Text Primary**: `#2C2C2C`
- **Text Secondary**: `#6B6B6B`

### Typography
- **Headings**: Playfair Display (serif)
- **Body**: Inter (sans-serif)
- **Icons**: Sparkle (✨) for styling tips, Calendar (📋) for occasions

## 📊 API Endpoints

### `POST /api/images/upload`
Upload and process fashion images
- **Input**: Multipart form data with image file
- **Output**: Image ID, URLs, and analysis results

### `POST /api/fashion/query`
Query fashion items with AI
- **Input**: `{ "query": "your question", "designer_id": "123" }`
- **Output**: AI answer, relevant images, token usage

### `DELETE /api/images/{image_id}`
Delete an image and its data
- **Input**: Image ID in path
- **Output**: Deletion confirmation

### `GET /api/health`
Health check and service status
- **Output**: Service status and configuration state

## 🔧 Configuration

### Image Processing
- **Max Upload Size**: 10MB
- **Supported Formats**: JPEG, PNG, WebP
- **Thumbnail Sizes**: 200x200, 400x400, 800x800
- **Compression Quality**: 85%

### Search Configuration
- **Vector Dimensions**: 1536 (Ada embedding size)
- **Search Algorithm**: HNSW (Hierarchical Navigable Small World)
- **Top Results**: 10 items
- **Hybrid Search**: Vector + keyword matching

### Token Limits
- **GPT-4 Text**: 800 tokens max
- **GPT-4 Vision**: 1000 tokens max
- **Max Images per Vision Query**: 5 images

## 🐛 Troubleshooting

### Server Won't Start
- Check that all Azure credentials are correct in `.env`
- Verify Azure services are created and accessible
- Check workflow logs for detailed error messages

### Images Not Uploading
- Ensure Azure Blob Storage is configured
- Check file size (must be < 10MB)
- Verify supported format (JPEG, PNG, WebP)

### Search Returns No Results
- Upload some images first
- Wait a few seconds for indexing to complete
- Check that Azure AI Search index was created

### AI Not Responding
- Verify Azure OpenAI deployments exist
- Check API quotas and limits
- Review token usage in response

## 📝 Development Notes

### Adding New Features
1. Update relevant service in `backend/services/`
2. Add Pydantic models in `backend/models/schemas.py`
3. Create API endpoint in `backend/main.py`
4. Update frontend JavaScript to call new endpoint

### Debugging
- Check workflow logs in Replit
- Use `logger.info()` for application logs
- Monitor Azure portal for service health
- Test endpoints with `/api/health`

## 🎯 Future Enhancements

- Result caching for faster responses (5-minute cache)
- User authentication and designer profiles
- Advanced filtering by color, style, occasion
- Batch upload processing
- PDF export for fashion insights
- Social sharing features
- Trend analysis over time
- Wardrobe statistics dashboard

## 📄 License

This project is created for demonstration purposes. Azure services require valid subscriptions and will incur costs based on usage.

## 🙏 Acknowledgments

- Azure OpenAI for powerful language models
- Azure Computer Vision for fashion image analysis
- Azure AI Search for intelligent vector search
- Replit for the development environment

---

**Built with ❤️ using Azure AI Services**

For questions or issues, please check the Azure service documentation or review the code comments for implementation details.
