"""
Module 3: Visual Retrieval
Retrieves images for video segments.
"""
import requests
from pathlib import Path
from typing import List, Dict
from config import PIPELINE_CONFIG
import os
from dotenv import load_dotenv

load_dotenv()

class VisualRetriever:
    def __init__(self):
        self.pexels_api_key = os.getenv("PEXELS_API_KEY")
        self.images_dir = Path(PIPELINE_CONFIG["assets_dir"]) / "images"
        self.images_dir.mkdir(parents=True, exist_ok=True)
    
    def search_pexels(self, query: str, per_page: int = 5) -> List[str]:
        """Search Pexels for images."""
        if not self.pexels_api_key:
            print("Warning: PEXELS_API_KEY not set, using placeholder images")
            return []
        
        url = "https://api.pexels.com/v1/search"
        headers = {"Authorization": self.pexels_api_key}
        params = {"query": query, "per_page": per_page}
        
        try:
            response = requests.get(url, headers=headers, params=params)
            response.raise_for_status()
            data = response.json()
            return [photo['src']['large'] for photo in data.get('photos', [])]
        except Exception as e:
            print(f"Error searching Pexels: {e}")
            return []
    
    def download_image(self, url: str, output_path: Path):
        """Download image from URL."""
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            with open(output_path, 'wb') as f:
                f.write(response.content)
        except Exception as e:
            print(f"Error downloading image: {e}")
    
    def process_fact(self, fact: Dict) -> List[Path]:
        """Process a single fact and return image paths."""
        fact_id = fact['id']
        query = fact.get('visual_query', '')
        
        image_urls = self.search_pexels(query, per_page=3)
        image_paths = []
        
        for i, url in enumerate(image_urls):
            image_path = self.images_dir / f"fact_{fact_id:03d}_{i:02d}.jpg"
            self.download_image(url, image_path)
            image_paths.append(image_path)
        
        return image_paths
    
    def process_script(self, script: List[Dict]):
        """Process entire script."""
        for fact in script:
            try:
                self.process_fact(fact)
            except Exception as e:
                print(f"Error processing fact {fact['id']}: {e}")
