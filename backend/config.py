from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Azure OpenAI
    AZURE_OPENAI_ENDPOINT: str
    AZURE_OPENAI_KEY: str
    AZURE_OPENAI_API_VERSION: str = "2024-02-15-preview"
    GPT4_DEPLOYMENT_NAME: str = "gpt-4"
    GPT4_VISION_DEPLOYMENT_NAME: str = "gpt-4-vision"
    EMBEDDING_DEPLOYMENT_NAME: str = "text-embedding-ada-002"
    
    # Azure Blob Storage
    AZURE_STORAGE_CONNECTION_STRING: str
    AZURE_STORAGE_ACCOUNT_NAME: str
    AZURE_STORAGE_ACCOUNT_KEY: str
    
    # Azure AI Search
    AZURE_SEARCH_ENDPOINT: str
    AZURE_SEARCH_ADMIN_KEY: str
    AZURE_SEARCH_INDEX_NAME: str = "fashion-index"
    
    # Azure Computer Vision
    AZURE_VISION_ENDPOINT: str
    AZURE_VISION_KEY: str
    
    # Application
    ENVIRONMENT: str = "development"
    PORT: int = 5000
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
