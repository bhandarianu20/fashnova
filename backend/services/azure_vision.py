from azure.ai.vision.imageanalysis import ImageAnalysisClient
from azure.ai.vision.imageanalysis.models import VisualFeatures
from azure.core.credentials import AzureKeyCredential
from config import settings
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)


class AzureVisionService:
    """Handle Azure Computer Vision image analysis"""
    
    def __init__(self):
        self.client = ImageAnalysisClient(
            endpoint=settings.AZURE_VISION_ENDPOINT,
            credential=AzureKeyCredential(settings.AZURE_VISION_KEY)
        )
    
    def analyze_fashion_image(self, image_data: bytes) -> Dict:
        """
        Analyze fashion image to extract tags, description, colors, and objects
        
        Args:
            image_data: Image data as bytes
            
        Returns:
            Dictionary with analysis results
        """
        try:
            result = self.client.analyze(
                image_data=image_data,
                visual_features=[
                    VisualFeatures.CAPTION,
                    VisualFeatures.TAGS,
                    VisualFeatures.OBJECTS,
                    VisualFeatures.READ
                ]
            )
            
            caption = result.caption.text if result.caption and hasattr(result.caption, 'text') else "No description available"
            
            tags = []
            if result.tags and hasattr(result.tags, 'list'):
                tags = [tag.name for tag in result.tags.list if hasattr(tag, 'name')]
            elif result.tags:
                tags = [tag.name for tag in result.tags if hasattr(tag, 'name')]
            
            objects = []
            if result.objects and hasattr(result.objects, 'list'):
                objects = [obj.tags[0].name if obj.tags and len(obj.tags) > 0 and hasattr(obj.tags[0], 'name') else "object" 
                          for obj in result.objects.list]
            elif result.objects:
                objects = [obj.tags[0].name if hasattr(obj, 'tags') and obj.tags and len(obj.tags) > 0 and hasattr(obj.tags[0], 'name') else "object" 
                          for obj in result.objects]
            
            colors = self._extract_fashion_colors(tags)
            
            analysis = {
                "description": caption,
                "tags": tags[:10],
                "objects": objects[:5],
                "colors": colors
            }
            
            logger.info(f"Image analysis completed: {len(tags)} tags, {len(objects)} objects")
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing image: {str(e)}")
            return {
                "description": "Fashion item",
                "tags": ["fashion", "clothing"],
                "objects": [],
                "colors": []
            }
    
    def _extract_fashion_colors(self, tags: List[str]) -> List[str]:
        """Extract color-related tags from all tags"""
        color_keywords = [
            'red', 'blue', 'green', 'yellow', 'black', 'white', 'gray', 'grey',
            'brown', 'pink', 'purple', 'orange', 'beige', 'navy', 'cream',
            'gold', 'silver', 'maroon', 'turquoise', 'khaki', 'denim'
        ]
        
        colors = []
        for tag in tags:
            tag_lower = tag.lower()
            for color in color_keywords:
                if color in tag_lower and color not in colors:
                    colors.append(color)
        
        return colors[:5]
