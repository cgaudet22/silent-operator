"""
Module 5: Metadata Generator
Generates YouTube metadata (title, description, tags).
"""
from typing import List, Dict

class MetadataGenerator:
    def generate_metadata(self, script: List[Dict], topic: str) -> Dict:
        """Generate YouTube metadata."""
        title = f"101 Amazing Facts About {topic} | Sleep & Relaxation"
        description = f"""Discover 101 fascinating facts about {topic} in this relaxing sleep and relaxation video.

Perfect for:
- Falling asleep
- Background ambiance
- Learning while relaxing
- Meditation and mindfulness

Topic: {topic}
Total Facts: {len(script)}

#Sleep #Relaxation #Facts #Education #{topic.replace(' ', '')}"""
        
        tags = [
            "sleep",
            "relaxation",
            "facts",
            "education",
            topic.lower(),
            "sleep sounds",
            "ambient",
            "meditation"
        ]
        
        return {
            "title": title,
            "description": description,
            "tags": tags,
            "category": "Education",
            "privacy": "public"
        }
