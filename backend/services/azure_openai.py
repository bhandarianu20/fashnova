from openai import AzureOpenAI
from backend.config import settings
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)


class AzureOpenAIService:
    """Handle Azure OpenAI operations for embeddings and chat completions"""
    
    def __init__(self):
        self.client = AzureOpenAI(
            azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
            api_key=settings.AZURE_OPENAI_KEY,
            api_version=settings.AZURE_OPENAI_API_VERSION
        )
    
    def generate_embedding(self, text: str) -> List[float]:
        """
        Generate text embedding using Ada model
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector
        """
        try:
            response = self.client.embeddings.create(
                input=text,
                model=settings.EMBEDDING_DEPLOYMENT_NAME
            )
            embedding = response.data[0].embedding
            logger.info(f"Generated embedding for text (length: {len(text)})")
            return embedding
        except Exception as e:
            logger.error(f"Error generating embedding: {str(e)}")
            raise Exception(f"Failed to generate embedding: {str(e)}")
    
    def chat_completion_text(self, messages: List[Dict[str, str]], max_tokens: int = 800) -> tuple[str, int]:
        """
        Generate chat completion using GPT-4 (text only)
        
        Args:
            messages: List of message dictionaries
            max_tokens: Maximum tokens to generate
            
        Returns:
            Tuple of (response_text, tokens_used)
        """
        try:
            response = self.client.chat.completions.create(
                model=settings.GPT4_DEPLOYMENT_NAME,
                messages=messages,
                max_tokens=max_tokens,
                temperature=0.7
            )
            
            answer = response.choices[0].message.content
            tokens_used = response.usage.total_tokens
            
            logger.info(f"GPT-4 text completion: {tokens_used} tokens used")
            return answer, tokens_used
            
        except Exception as e:
            logger.error(f"Error in chat completion: {str(e)}")
            raise Exception(f"Failed to generate response: {str(e)}")
    
    def chat_completion_vision(self, text: str, image_urls: List[str], max_tokens: int = 1000) -> tuple[str, int]:
        """
        Generate chat completion using GPT-4 Vision
        
        Args:
            text: User query
            image_urls: List of image URLs with SAS tokens
            max_tokens: Maximum tokens to generate
            
        Returns:
            Tuple of (response_text, tokens_used)
        """
        try:
            content = [{"type": "text", "text": text}]
            
            for url in image_urls[:5]:
                content.append({
                    "type": "image_url",
                    "image_url": {"url": url}
                })
            
            messages = [
                {
                    "role": "system",
                    "content": "You are a professional fashion designer and stylist. Analyze fashion items and provide expert styling advice, trend insights, and outfit recommendations."
                },
                {
                    "role": "user",
                    "content": content
                }
            ]
            
            response = self.client.chat.completions.create(
                model=settings.GPT4_VISION_DEPLOYMENT_NAME,
                messages=messages,
                max_tokens=max_tokens,
                temperature=0.7
            )
            
            answer = response.choices[0].message.content
            tokens_used = response.usage.total_tokens
            
            logger.info(f"GPT-4 Vision completion: {tokens_used} tokens used, {len(image_urls)} images")
            return answer, tokens_used
            
        except Exception as e:
            logger.error(f"Error in vision completion: {str(e)}")
            raise Exception(f"Failed to generate vision response: {str(e)}")
