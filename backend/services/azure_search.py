from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    SearchIndex,
    SimpleField,
    SearchableField,
    SearchField,
    SearchFieldDataType,
    VectorSearch,
    VectorSearchProfile,
    HnswAlgorithmConfiguration
)
from azure.core.credentials import AzureKeyCredential
from backend.config import settings
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)


class AzureSearchService:
    """Handle Azure AI Search operations with vector search"""
    
    def __init__(self):
        credential = AzureKeyCredential(settings.AZURE_SEARCH_ADMIN_KEY)
        self.index_client = SearchIndexClient(
            endpoint=settings.AZURE_SEARCH_ENDPOINT,
            credential=credential
        )
        self.search_client = SearchClient(
            endpoint=settings.AZURE_SEARCH_ENDPOINT,
            index_name=settings.AZURE_SEARCH_INDEX_NAME,
            credential=credential
        )
        self._ensure_index_exists()
    
    def _ensure_index_exists(self):
        """Create search index if it doesn't exist"""
        try:
            existing_indexes = [index.name for index in self.index_client.list_indexes()]
            
            if settings.AZURE_SEARCH_INDEX_NAME not in existing_indexes:
                self.create_index()
            else:
                logger.info(f"Index {settings.AZURE_SEARCH_INDEX_NAME} already exists")
        except Exception as e:
            logger.error(f"Error checking index existence: {str(e)}")
    
    def create_index(self) -> None:
        """Create the fashion search index with vector search capability"""
        try:
            vector_search = VectorSearch(
                profiles=[
                    VectorSearchProfile(
                        name="fashion-vector-profile",
                        algorithm_configuration_name="fashion-algorithm"
                    )
                ],
                algorithms=[
                    HnswAlgorithmConfiguration(name="fashion-algorithm")
                ]
            )
            
            fields = [
                SimpleField(name="image_id", type=SearchFieldDataType.String, key=True),
                SearchableField(name="description", type=SearchFieldDataType.String),
                SearchableField(name="tags", type=SearchFieldDataType.Collection(SearchFieldDataType.String)),
                SearchableField(name="colors", type=SearchFieldDataType.Collection(SearchFieldDataType.String)),
                SimpleField(name="designer_id", type=SearchFieldDataType.String, filterable=True),
                SimpleField(name="upload_date", type=SearchFieldDataType.String),
                SimpleField(name="original_blob", type=SearchFieldDataType.String),
                SimpleField(name="thumbnail_small", type=SearchFieldDataType.String),
                SimpleField(name="thumbnail_medium", type=SearchFieldDataType.String),
                SimpleField(name="thumbnail_large", type=SearchFieldDataType.String),
                SearchField(
                    name="embedding",
                    type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
                    searchable=True,
                    vector_search_dimensions=1536,
                    vector_search_profile_name="fashion-vector-profile"
                )
            ]
            
            index = SearchIndex(
                name=settings.AZURE_SEARCH_INDEX_NAME,
                fields=fields,
                vector_search=vector_search
            )
            
            self.index_client.create_index(index)
            logger.info(f"Created search index: {settings.AZURE_SEARCH_INDEX_NAME}")
            
        except Exception as e:
            logger.error(f"Error creating index: {str(e)}")
            raise Exception(f"Failed to create search index: {str(e)}")
    
    def index_document(self, document: Dict) -> None:
        """Index a fashion item document"""
        try:
            self.search_client.upload_documents(documents=[document])
            logger.info(f"Indexed document: {document.get('image_id')}")
        except Exception as e:
            logger.error(f"Error indexing document: {str(e)}")
            raise Exception(f"Failed to index document: {str(e)}")
    
    def search(self, query_embedding: List[float], designer_id: str, top_k: int = 10) -> List[Dict]:
        """
        Perform hybrid vector + keyword search
        
        Args:
            query_embedding: Query vector embedding
            designer_id: Filter by designer ID
            top_k: Number of results to return
            
        Returns:
            List of matching documents
        """
        try:
            results = self.search_client.search(
                search_text="*",
                vector_queries=[{
                    "kind": "vector",
                    "vector": query_embedding,
                    "fields": "embedding",
                    "k": top_k
                }],
                filter=f"designer_id eq '{designer_id}'",
                top=top_k
            )
            
            documents = []
            for result in results:
                doc = {
                    "image_id": result.get("image_id"),
                    "description": result.get("description"),
                    "tags": result.get("tags", []),
                    "colors": result.get("colors", []),
                    "original_blob": result.get("original_blob"),
                    "thumbnail_small": result.get("thumbnail_small"),
                    "thumbnail_medium": result.get("thumbnail_medium"),
                    "thumbnail_large": result.get("thumbnail_large"),
                    "score": result.get("@search.score", 0)
                }
                documents.append(doc)
            
            logger.info(f"Search returned {len(documents)} results")
            return documents
            
        except Exception as e:
            logger.error(f"Error searching: {str(e)}")
            return []
    
    def delete_document(self, image_id: str) -> None:
        """Delete a document from the index"""
        try:
            self.search_client.delete_documents(documents=[{"image_id": image_id}])
            logger.info(f"Deleted document: {image_id}")
        except Exception as e:
            logger.error(f"Error deleting document: {str(e)}")
