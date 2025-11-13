import httpx
from config import settings
from typing import Dict, List
import logging
import json

logger = logging.getLogger(__name__)


class AzureVisionService:
    """Handle Azure Function-based image analysis"""
    
    AZURE_FUNCTION_URL = "https://blobdesc.azurewebsites.net/api/analyze-image"
    
    COMPREHENSIVE_PROMPT = """Provide a comprehensive fashion product analysis with the following detailed information:

**Product Details:**
- Product Category (e.g., dress, shirt, pants, jacket, accessories)
- Specific Item Type (e.g., maxi dress, button-down shirt, skinny jeans)
- Gender/Target Audience
- Brand (if visible)

**Visual Characteristics:**
- Color Scheme: List all colors with specific shades (e.g., pastel peach, navy blue, charcoal grey)
- Fabric Type: Identify material (cotton, silk, denim, leather, polyester, etc.)
- Texture: Describe fabric texture (smooth, ribbed, textured, etc.)
- Pattern: Solid, striped, floral, geometric, etc.

**Design Elements:**
- Silhouette: Fit and shape (fitted, oversized, A-line, straight, etc.)
- Style Details: Neckline, sleeves, length, closures, embellishments
- Unique Features: Pockets, buttons, zippers, prints, embroidery

**Fashion Attributes:**
- Style Category: Casual, formal, business casual, athletic, evening wear
- Season Suitability: Spring, Summer, Fall, Winter, All-season
- Occasion: Work, party, casual outing, formal event, workout
- Fashion Trends: Modern, vintage, classic, contemporary

**Care & Material:**
- Material Composition (if visible)
- Care Instructions (inferred from fabric type)

**Styling Suggestions:**
- Best paired with
- Recommended accessories
- Suitable body types

Please be extremely detailed and specific. Extract every visible detail from the image."""
    
    def __init__(self):
        self.timeout = httpx.Timeout(60.0, connect=10.0)
    
    async def analyze_fashion_image_async(self, image_url: str) -> Dict:
        """
        Analyze fashion image using Azure Function with comprehensive prompt
        
        Args:
            image_url: SAS URL to the image in blob storage
            
        Returns:
            Dictionary with detailed analysis results
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                payload = {
                    "image_url": image_url,
                    "prompt": self.COMPREHENSIVE_PROMPT
                }
                
                logger.info(f"Calling Azure Function for image analysis...")
                response = await client.post(
                    self.AZURE_FUNCTION_URL,
                    headers={"Content-Type": "application/json"},
                    json=payload
                )
                
                response.raise_for_status()
                result = response.json()
                
                if result.get("success"):
                    analysis_text = result.get("analysis", "")
                    logger.info(f"Azure Function analysis completed: {len(analysis_text)} chars")
                    
                    # Parse the detailed analysis
                    parsed = self._parse_analysis(analysis_text)
                    return parsed
                else:
                    logger.error(f"Azure Function returned error: {result}")
                    return self._get_fallback_analysis()
                    
        except Exception as e:
            logger.error(f"Error calling Azure Function: {str(e)}")
            return self._get_fallback_analysis()
    
    def _parse_analysis(self, analysis_text: str) -> Dict:
        """Parse comprehensive analysis text into structured metadata"""
        analysis_lower = analysis_text.lower()
        
        # Extract item type and category
        item_types = ['dress', 'shirt', 'pants', 'jacket', 'skirt', 'coat', 'sweater', 'blouse', 'jeans', 'shoes', 'bag', 'accessory', 'top', 'bottom']
        item_type = next((t for t in item_types if t in analysis_lower), 'clothing')
        
        category_map = {
            'dress': 'dresses', 'skirt': 'dresses',
            'shirt': 'tops', 'blouse': 'tops', 'sweater': 'tops', 'top': 'tops',
            'pants': 'bottoms', 'jeans': 'bottoms', 'bottom': 'bottoms',
            'jacket': 'outerwear', 'coat': 'outerwear',
            'shoes': 'footwear',
            'bag': 'accessories', 'accessory': 'accessories'
        }
        category = category_map.get(item_type, 'clothing')
        
        # Extract colors from analysis
        colors = self._extract_colors_from_text(analysis_text)
        
        # Extract style
        styles = ['casual', 'formal', 'business', 'sporty', 'elegant', 'vintage', 'modern', 'athletic', 'contemporary']
        style = next((s for s in styles if s in analysis_lower), 'casual')
        
        # Extract season
        seasons = ['spring', 'summer', 'fall', 'winter', 'all-season']
        season = next((s for s in seasons if s in analysis_lower), 'all-season')
        
        # Extract occasion
        occasions = ['casual', 'formal', 'business', 'party', 'sports', 'everyday', 'work', 'workout']
        occasion = next((o for o in occasions if o in analysis_lower), 'casual')
        
        # Extract material
        materials = ['cotton', 'silk', 'wool', 'leather', 'denim', 'polyester', 'linen', 'satin', 'velvet', 'chiffon']
        material = next((m for m in materials if m in analysis_lower), 'unknown')
        
        # Extract tags from key phrases
        tags = self._extract_tags_from_analysis(analysis_text)
        
        # Create description (use first 200 chars of analysis)
        description = analysis_text[:200].strip() + "..." if len(analysis_text) > 200 else analysis_text.strip()
        
        return {
            "description": description,
            "detailed_description": analysis_text,  # Store full analysis
            "tags": tags,
            "colors": colors,
            "item_type": item_type,
            "category": category,
            "style": style,
            "season": season,
            "occasion": occasion,
            "material": material,
            "brand": "unknown"
        }
    
    def _extract_colors_from_text(self, text: str) -> List[str]:
        """Extract color mentions from analysis text"""
        color_keywords = [
            'red', 'blue', 'green', 'yellow', 'black', 'white', 'gray', 'grey',
            'brown', 'pink', 'purple', 'orange', 'beige', 'navy', 'cream',
            'gold', 'silver', 'maroon', 'turquoise', 'khaki', 'denim', 'peach',
            'lavender', 'mint', 'coral', 'charcoal', 'ivory', 'tan', 'burgundy'
        ]
        
        text_lower = text.lower()
        colors = []
        for color in color_keywords:
            if color in text_lower and color not in colors:
                colors.append(color)
        
        return colors[:5]
    
    def _extract_tags_from_analysis(self, text: str) -> List[str]:
        """Extract key fashion tags from analysis text"""
        tag_keywords = [
            'dress', 'shirt', 'pants', 'jacket', 'skirt', 'coat', 'sweater',
            'casual', 'formal', 'elegant', 'modern', 'vintage', 'classic',
            'oversized', 'fitted', 'loose', 'tight', 'flowy',
            'cotton', 'silk', 'denim', 'leather', 'wool',
            'striped', 'floral', 'solid', 'pattern', 'print',
            'button', 'zipper', 'pocket', 'sleeve', 'collar'
        ]
        
        text_lower = text.lower()
        tags = []
        for tag in tag_keywords:
            if tag in text_lower and tag not in tags:
                tags.append(tag)
        
        return tags[:15]
    
    def _get_fallback_analysis(self) -> Dict:
        """Return fallback analysis when Azure Function fails"""
        return {
            "description": "Fashion item",
            "detailed_description": "Fashion item - analysis pending",
            "tags": ["fashion", "clothing"],
            "colors": [],
            "item_type": "clothing",
            "category": "clothing",
            "style": "casual",
            "season": "all-season",
            "occasion": "casual",
            "material": "unknown",
            "brand": "unknown"
        }
    
    def extract_fashion_metadata(self, analysis: Dict, filename: str) -> Dict:
        """Extract fashion metadata from analysis (already parsed)"""
        return {
            'item_type': analysis.get('item_type', 'clothing'),
            'category': analysis.get('category', 'clothing'),
            'style': analysis.get('style', 'casual'),
            'season': analysis.get('season', 'all-season'),
            'occasion': analysis.get('occasion', 'casual'),
            'material': analysis.get('material', 'unknown'),
            'brand': analysis.get('brand', 'unknown')
        }
