import os
from openai import OpenAI

class ContentService:
    """Service for generating AI-powered tour narratives"""

    def __init__(self):
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            print("WARNING: OPENAI_API_KEY not set. AI content generation will fail.")
        self.client = OpenAI(api_key=api_key) if api_key else None
        self.cache = {}  # Cache generated narratives

    def generate_narrative(self, poi_id, poi_name, poi_type, direction, significance='medium', wikipedia_summary=None):
        """
        Generate AI narrative for a point of interest
        Returns: { "narrative": string, "duration_estimate": float }
        """
        # Check cache first
        cache_key = f"{poi_id}_{poi_name}"
        if cache_key in self.cache:
            return self.cache[cache_key]

        if not self.client:
            # Fallback if no API key
            return {
                "narrative": f"{direction.capitalize()}, you'll see {poi_name}. This is a {poi_type} in London.",
                "duration_estimate": 10
            }

        # Determine target length based on significance
        if significance == 'high':
            target_duration = "90 to 120 seconds"
            word_count = "150-200 words"
        elif significance == 'medium':
            target_duration = "45 to 60 seconds"
            word_count = "75-100 words"
        else:
            target_duration = "20 to 30 seconds"
            word_count = "35-50 words"

        # Create prompt for AI
        prompt = f"""You are a knowledgeable tour guide on a London double-decker bus. Create an engaging audio tour narrative for the following location.

Location: {poi_name}
Type: {poi_type}
Direction: {direction}
Target length: {target_duration} when spoken ({word_count})

Requirements:
1. Start with a brief visual description so passengers know what to look for (e.g., "a three-story red brick building")
2. Include the direction clearly at the beginning (e.g., "{direction}, you'll see...")
3. Share interesting historical facts, stories, or cultural significance
4. Use a conversational, engaging tone
5. Focus on lesser-known facts that locals would appreciate, not just tourist information
6. End naturally without prompting questions or further exploration
7. DO NOT use phrases like "stay tuned" or "coming up next"
8. Write ONLY the narrative text that will be spoken - no stage directions or meta-commentary

{f"Additional context from Wikipedia: {wikipedia_summary[:500]}" if wikipedia_summary else ""}

Narrative:"""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",  # Fast and cost-effective
                messages=[
                    {"role": "system", "content": "You are an expert London tour guide creating engaging audio narratives."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=300
            )

            narrative_text = response.choices[0].message.content.strip()

            # Estimate duration (average speaking rate: ~150 words per minute)
            word_count = len(narrative_text.split())
            duration_estimate = (word_count / 150) * 60  # Convert to seconds

            result = {
                "narrative": narrative_text,
                "duration_estimate": duration_estimate
            }

            # Cache the result
            self.cache[cache_key] = result

            return result

        except Exception as e:
            print(f"Error generating narrative: {e}")
            # Return fallback
            return {
                "narrative": f"{direction.capitalize()}, you'll see {poi_name}. This {poi_type} is one of London's notable landmarks.",
                "duration_estimate": 8
            }
