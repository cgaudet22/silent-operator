"""
Module 1: Script Generator
Generates JSON script with facts for the video.
"""
import json
import re
from typing import List, Dict
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

class ScriptGenerator:
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.num_facts = 101
    
    def _generate_example_fact(self) -> Dict:
        """Generate an example fact for the prompt."""
        return {
            "id": 1,
            "text": "Fact number 1. The Hubble Space Telescope has captured over one million images of the universe since its deployment in 1990. Its primary mirror is 2.4 meters wide and can see galaxies billions of light-years away.",
            "visual_query": "Hubble space telescope galaxies",
            "duration_estimate": 98
        }
    
    def _validate_fact(self, fact: Dict) -> bool:
        """Validate that fact doesn't contain placeholder text."""
        text = fact.get('text', '').lower()
        placeholder_patterns = [
            'placeholder', 'lorem ipsum', 'example text', 'sample content',
            'fact number x', 'insert fact here', 'your fact here'
        ]
        return not any(pattern in text for pattern in placeholder_patterns)
    
    def generate_facts_batch(self, topic: str, num_facts: int) -> List[Dict]:
        """Generate a batch of facts using OpenAI."""
        example = self._generate_example_fact()
        
        prompt = f"""Generate {num_facts} interesting facts about {topic}. Each fact should be:
- 80-150 words long
- Educational and engaging
- Suitable for a sleep/relaxation video
- Include a visual query (2-5 words) for image search
- Include duration estimate (in seconds, typically 80-120)

Return ONLY a valid JSON array. Each fact must have:
- "id": sequential number 1-{num_facts}
- "text": the fact text starting with "Fact number X. "
- "visual_query": short query for image search
- "duration_estimate": estimated duration in seconds

Example format:
{json.dumps([example], indent=2)}

Generate {num_facts} facts now. Return ONLY the JSON array, no other text."""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a fact generator. Return only valid JSON arrays."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
            )
            
            content = response.choices[0].message.content.strip()
            # Extract JSON from response
            json_match = re.search(r'\[.*\]', content, re.DOTALL)
            if json_match:
                facts = json.loads(json_match.group())
                # Validate and filter facts
                validated_facts = [f for f in facts if self._validate_fact(f)]
                # Ensure sequential IDs
                for i, fact in enumerate(validated_facts, 1):
                    fact['id'] = i
                return validated_facts[:num_facts]
            return []
        except Exception as e:
            print(f"Error generating facts: {e}")
            return []
    
    def generate_script(self, topic: str) -> List[Dict]:
        """Generate complete script with facts."""
        print(f"Generating {self.num_facts} facts about {topic}...")
        facts = self.generate_facts_batch(topic, self.num_facts)
        
        if len(facts) < self.num_facts:
            print(f"Warning: Only generated {len(facts)} facts, expected {self.num_facts}")
        
        return facts
