import os
import openai
from typing import Dict, Optional, List
from app.models import TaskPriority
import json
import logging

logger = logging.getLogger(__name__)

class AIService:
    """AI service for intelligent task analysis and suggestions"""
    
    def __init__(self):
        self.client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        self.model = "gpt-3.5-turbo"
    
    def analyze_task(self, title: str, description: Optional[str] = None) -> Optional[Dict]:
        """
        Analyze a task and provide AI-powered suggestions
        
        Returns:
            Dict with suggestions:
            - suggested_priority: TaskPriority enum value
            - category: str (e.g., 'work', 'personal', 'learning')
            - estimated_hours: float
            - tags: List[str]
        """
        try:
            prompt = self._build_analysis_prompt(title, description)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self._get_system_prompt()},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
                temperature=0.3
            )
            
            content = response.choices[0].message.content.strip()
            suggestions = json.loads(content)
            
            # Validate and sanitize suggestions
            return self._validate_suggestions(suggestions)
            
        except Exception as e:
            logger.error(f"AI analysis failed: {e}")
            return None
    
    def suggest_task_improvements(self, task_data: Dict) -> Optional[Dict]:
        """Suggest improvements for existing task"""
        try:
            prompt = f"""
            Review this task and suggest improvements:
            
            Title: {task_data.get('title', '')}
            Description: {task_data.get('description', '')}
            Current Priority: {task_data.get('priority', '')}
            
            Provide suggestions for:
            1. Better title clarity
            2. Missing details in description
            3. Subtasks breakdown
            4. Priority adjustment reasoning
            
            Respond in JSON format.
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a task management expert. Provide concise, actionable suggestions."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=400,
                temperature=0.4
            )
            
            content = response.choices[0].message.content.strip()
            return json.loads(content)
            
        except Exception as e:
            logger.error(f"Task improvement suggestions failed: {e}")
            return None
    
    def generate_task_ideas(self, context: str, count: int = 5) -> Optional[List[str]]:
        """Generate task ideas based on context"""
        try:
            prompt = f"""
            Generate {count} specific, actionable task ideas based on this context:
            {context}
            
            Each idea should be:
            - Specific and measurable
            - Realistic and achievable
            - Clear and concise
            
            Respond as a JSON array of strings.
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a productivity expert. Generate practical task ideas."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
                temperature=0.7
            )
            
            content = response.choices[0].message.content.strip()
            return json.loads(content)
            
        except Exception as e:
            logger.error(f"Task idea generation failed: {e}")
            return None
    
    def _get_system_prompt(self) -> str:
        """Get the system prompt for task analysis"""
        return """
        You are an intelligent task assistant. Analyze tasks and provide structured suggestions.
        
        Always respond in valid JSON format with these exact keys:
        {
            "suggested_priority": "low|medium|high|urgent",
            "category": "work|personal|learning|health|finance|other",
            "estimated_hours": number (float, 0.5-40),
            "tags": ["tag1", "tag2", "tag3"]
        }
        
        Guidelines:
        - Priority: Consider urgency, importance, and impact
        - Category: Choose the most appropriate category
        - Estimated hours: Be realistic, consider complexity
        - Tags: Provide 2-4 relevant, lowercase tags
        
        Be conservative with estimates and priorities.
        """
    
    def _build_analysis_prompt(self, title: str, description: Optional[str]) -> str:
        """Build the prompt for task analysis"""
        prompt = f"Analyze this task:\n\nTitle: {title}"
        if description:
            prompt += f"\nDescription: {description}"
        prompt += "\n\nProvide your analysis in the specified JSON format."
        return prompt
    
    def _validate_suggestions(self, suggestions: Dict) -> Dict:
        """Validate and sanitize AI suggestions"""
        validated = {}
        
        # Validate priority
        priority = suggestions.get('suggested_priority', 'medium')
        if priority in [p.value for p in TaskPriority]:
            validated['suggested_priority'] = TaskPriority(priority)
        else:
            validated['suggested_priority'] = TaskPriority.MEDIUM
        
        # Validate category
        valid_categories = ['work', 'personal', 'learning', 'health', 'finance', 'other']
        category = suggestions.get('category', 'other')
        validated['category'] = category if category in valid_categories else 'other'
        
        # Validate estimated hours
        try:
            hours = float(suggestions.get('estimated_hours', 1))
            validated['estimated_hours'] = max(0.5, min(40, hours))
        except (ValueError, TypeError):
            validated['estimated_hours'] = 1.0
        
        # Validate tags
        tags = suggestions.get('tags', [])
        if isinstance(tags, list):
            validated['tags'] = [str(tag).lower().strip() for tag in tags[:5] if tag]
        else:
            validated['tags'] = []
        
        return validated
