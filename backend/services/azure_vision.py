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
    
    def extract_fashion_metadata(self, analysis: Dict, filename: str) -> Dict:
        """Extract rich fashion metadata from vision analysis"""
        tags = analysis.get('tags', [])
        description = analysis.get('description', '').lower()
        colors = analysis.get('colors', [])
        
        item_types = ['dress', 'shirt', 'pants', 'jacket', 'skirt', 'coat', 'sweater', 'blouse', 'jeans', 'shoes', 'bag', 'accessory']
        item_type = next((t for t in item_types if t in description or any(t in tag.lower() for tag in tags)), 'clothing')
        
        categories = ['dresses', 'tops', 'bottoms', 'outerwear', 'footwear', 'accessories']
        category_map = {
            'dress': 'dresses', 'skirt': 'dresses',
            'shirt': 'tops', 'blouse': 'tops', 'sweater': 'tops',
            'pants': 'bottoms', 'jeans': 'bottoms',
            'jacket': 'outerwear', 'coat': 'outerwear',
            'shoes': 'footwear',
            'bag': 'accessories', 'accessory': 'accessories'
        }
        category = category_map.get(item_type, 'clothing')
        
        styles = ['casual', 'formal', 'business', 'sporty', 'elegant', 'vintage', 'modern']
        style = next((s for s in styles if s in description or any(s in tag.lower() for tag in tags)), 'casual')
        
        seasons = ['spring', 'summer', 'fall', 'winter', 'all-season']
        season_keywords = {
            'summer': ['summer', 'light', 'sleeveless', 'shorts'],
            'winter': ['winter', 'warm', 'coat', 'sweater', 'jacket'],
            'spring': ['spring', 'light jacket'],
            'fall': ['fall', 'autumn']
        }
        season = 'all-season'
        for s, keywords in season_keywords.items():
            if any(k in description or any(k in tag.lower() for tag in tags) for k in keywords):
                season = s
                break
        
        occasions = ['casual', 'formal', 'business', 'party', 'sports', 'everyday']
        occasion = next((o for o in occasions if o in description or any(o in tag.lower() for tag in tags)), 'casual')
        
        materials = ['cotton', 'silk', 'wool', 'leather', 'denim', 'polyester', 'linen']
        material = next((m for m in materials if m in description or any(m in tag.lower() for tag in tags)), 'unknown')
        
        return {
            'item_type': item_type,
            'category': category,
            'style': style,
            'season': season,
            'occasion': occasion,
            'material': material,
            'brand': 'unknown'
        }
