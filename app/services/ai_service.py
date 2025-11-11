from typing import Dict, List
from openai import OpenAI
from app.core.config import settings
import json


class AIService:
    def __init__(self):
        self.client = None
        if settings.OPENAI_API_KEY:
            self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
    
    async def analyze_meeting(self, transcription: str, account_name: str, meeting_title: str) -> Dict:
        if not self.client:
            return self._generate_mock_analysis(transcription, account_name, meeting_title)
        
        try:
            prompt = f"""
Analyze the following meeting transcription and provide a structured analysis:

Account: {account_name}
Meeting: {meeting_title}

Transcription:
{transcription}

Please provide:
1. Executive Summary (2-3 sentences)
2. Meeting Context (what was discussed)
3. Pain Points (list of client challenges mentioned)
4. Suggested Solutions (based on pain points)
5. Next Steps (action items)
6. Email Suggestion (draft follow-up email)
7. CRM Update Summary (brief summary for CRM notes)

Format your response as JSON with these exact keys:
- executive_summary
- meeting_context
- pain_points (array)
- suggested_solutions (array)
- next_steps (array)
- email_suggestion
- crm_update_summary
"""
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a sales assistant specialized in Key Account Management. Analyze meetings and provide actionable insights."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=1500
            )
            
            content = response.choices[0].message.content
            
            try:
                analysis = json.loads(content)
            except json.JSONDecodeError:
                analysis = self._parse_text_response(content)
            
            return analysis
            
        except Exception as e:
            print(f"AI analysis error: {e}")
            return self._generate_mock_analysis(transcription, account_name, meeting_title)
    
    def _generate_mock_analysis(self, transcription: str, account_name: str, meeting_title: str) -> Dict:
        words = transcription.split()
        word_count = len(words)
        
        return {
            "executive_summary": f"Meeting with {account_name} regarding {meeting_title}. Discussed key business challenges and potential solutions. Strong engagement and interest in moving forward.",
            "meeting_context": f"This was a {word_count}-word discussion covering the client's current situation, challenges, and opportunities for improvement.",
            "pain_points": [
                "Need for better process efficiency",
                "Lack of integrated tools",
                "Difficulty tracking key metrics"
            ],
            "suggested_solutions": [
                "Implement automated workflow system",
                "Integrate existing tools into unified platform",
                "Set up real-time dashboard for metrics tracking"
            ],
            "next_steps": [
                "Schedule follow-up demo",
                "Prepare detailed proposal",
                "Connect with technical team",
                "Send pricing information"
            ],
            "email_suggestion": f"Hi [Name],\n\nThank you for taking the time to meet today. I really enjoyed our discussion about {meeting_title}.\n\nBased on our conversation, I understand your main challenges are around process efficiency and tool integration. I believe we can help address these with our solution.\n\nNext steps:\n- I'll send over a detailed proposal by end of week\n- Let's schedule a demo for next week\n\nLooking forward to working together!\n\nBest regards",
            "crm_update_summary": f"Met with {account_name} - {meeting_title}. Positive engagement. Identified 3 key pain points. Proposed solutions well-received. Next: send proposal and schedule demo."
        }
    
    def _parse_text_response(self, content: str) -> Dict:
        return {
            "executive_summary": "AI analysis completed. Please review the full transcription for details.",
            "meeting_context": content[:200] if len(content) > 200 else content,
            "pain_points": ["Extracted from AI response"],
            "suggested_solutions": ["Review AI recommendations"],
            "next_steps": ["Follow up with client"],
            "email_suggestion": "Please customize based on meeting discussion.",
            "crm_update_summary": "Meeting analyzed by AI. Review insights for details."
        }


ai_service = AIService()
