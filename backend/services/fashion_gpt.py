from backend.services.azure_openai import AzureOpenAIService
from backend.services.azure_search import AzureSearchService
from backend.services.azure_storage import AzureStorageService
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)


class FashionGPTService:
    """Main service for fashion GPT queries with smart routing"""
    
    VISION_KEYWORDS = [
        'compare', 'which is better', 'analyze in detail', 'styling advice',
        'outfit combination', 'fashion critique', 'quality assessment',
        'best for', 'recommend between', 'difference between', 'which one'
    ]
    
    def __init__(self):
        self.openai_service = AzureOpenAIService()
        self.search_service = AzureSearchService()
        self.storage_service = AzureStorageService()
    
    def query(self, question: str, designer_id: str) -> Dict:
        """
        Process fashion query with smart routing
        
        Args:
            question: User's fashion query
            designer_id: Designer identifier
            
        Returns:
            Dictionary with answer, images, and metadata
        """
        try:
            query_embedding = self.openai_service.generate_embedding(question)
            
            search_results = self.search_service.search(
                query_embedding=query_embedding,
                designer_id=designer_id,
                top_k=10
            )
            
            if not search_results:
                return {
                    "answer": "I don't have any fashion items in your collection yet. Please upload some images to get started!",
                    "images": [],
                    "tokens_used": 0,
                    "query_type": "empty"
                }
            
            needs_vision = self._needs_vision_analysis(question)
            
            if needs_vision:
                answer, tokens = self._analyze_with_vision(question, search_results[:5])
                query_type = "vision"
            else:
                answer, tokens = self._analyze_with_text(question, search_results[:10])
                query_type = "text"
            
            images = self._prepare_image_results(search_results[:6])
            
            return {
                "answer": answer,
                "images": images,
                "tokens_used": tokens,
                "query_type": query_type
            }
            
        except Exception as e:
            logger.error(f"Error processing query: {str(e)}")
            return {
                "answer": f"I encountered an error processing your request. Please try again or rephrase your question.",
                "images": [],
                "tokens_used": 0,
                "query_type": "error"
            }
    
    def _needs_vision_analysis(self, query: str) -> bool:
        """Determine if query needs GPT-4 Vision or just GPT-4 text"""
        query_lower = query.lower()
        return any(keyword in query_lower for keyword in self.VISION_KEYWORDS)
    
    def _analyze_with_text(self, question: str, items: List[Dict]) -> tuple[str, int]:
        """Use GPT-4 with text descriptions only (cost-effective)"""
        
        items_context = []
        for idx, item in enumerate(items, 1):
            context = f"{idx}. {item['description']}"
            if item.get('tags'):
                context += f" | Tags: {', '.join(item['tags'][:5])}"
            if item.get('colors'):
                context += f" | Colors: {', '.join(item['colors'])}"
            items_context.append(context)
        
        context_text = "\n".join(items_context)
        
        messages = [
            {
                "role": "system",
                "content": "You are FashNova AI, a professional fashion designer and stylist. Provide expert fashion advice, styling tips, and trend insights. Format your responses beautifully with clear sections for styling tips and occasion recommendations."
            },
            {
                "role": "user",
                "content": f"Based on these fashion items from my collection:\n\n{context_text}\n\nQuestion: {question}\n\nProvide detailed styling advice and recommendations."
            }
        ]
        
        return self.openai_service.chat_completion_text(messages, max_tokens=800)
    
    def _analyze_with_vision(self, question: str, items: List[Dict]) -> tuple[str, int]:
        """Use GPT-4 Vision with actual images (for complex analysis)"""
        
        image_urls = []
        for item in items:
            try:
                url = self.storage_service.generate_sas_url(
                    blob_name=item['thumbnail_medium'],
                    container='thumbnails',
                    expiry_hours=1
                )
                image_urls.append(url)
            except Exception as e:
                logger.error(f"Error generating SAS URL: {str(e)}")
        
        if not image_urls:
            return self._analyze_with_text(question, items)
        
        prompt = f"Analyze these fashion items and answer: {question}\n\nProvide detailed styling advice, comparisons, and recommendations."
        
        return self.openai_service.chat_completion_vision(
            text=prompt,
            image_urls=image_urls,
            max_tokens=1000
        )
    
    def _prepare_image_results(self, items: List[Dict]) -> List[Dict]:
        """Prepare image results with SAS URLs for frontend"""
        
        results = []
        for item in items:
            try:
                thumbnail_url = self.storage_service.generate_sas_url(
                    blob_name=item['thumbnail_large'],
                    container='thumbnails',
                    expiry_hours=24
                )
                
                results.append({
                    "image_id": item['image_id'],
                    "url": thumbnail_url,
                    "description": item['description'],
                    "tags": item.get('tags', []),
                    "colors": item.get('colors', [])
                })
            except Exception as e:
                logger.error(f"Error preparing image result: {str(e)}")
        
        return results
