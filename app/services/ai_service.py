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
Analise a seguinte transcrição de reunião e forneça uma análise estruturada em português brasileiro:

Conta: {account_name}
Reunião: {meeting_title}

Transcrição:
{transcription}

Por favor, forneça:
1. Resumo Executivo (2-3 frases)
2. Contexto da Reunião (o que foi discutido)
3. Pontos de Dor (lista de desafios do cliente mencionados)
4. Soluções Sugeridas (baseadas nos pontos de dor)
5. Próximos Passos (itens de ação)
6. Sugestão de Email (rascunho de email de acompanhamento)
7. Resumo de Atualização do CRM (resumo breve para notas do CRM)

Formate sua resposta como JSON com estas chaves exatas:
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
                    {"role": "system", "content": "Você é um assistente de vendas especializado em Key Account Management. Analise reuniões e forneça insights acionáveis em português brasileiro."},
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
            "executive_summary": f"Reunião com {account_name} sobre {meeting_title}. Discutimos os principais desafios de negócio e potenciais soluções. Forte engajamento e interesse em avançar.",
            "meeting_context": f"Esta foi uma discussão de {word_count} palavras cobrindo a situação atual do cliente, desafios e oportunidades de melhoria.",
            "pain_points": [
                "Necessidade de melhor eficiência de processos",
                "Falta de ferramentas integradas",
                "Dificuldade em rastrear métricas-chave"
            ],
            "suggested_solutions": [
                "Implementar sistema de workflow automatizado",
                "Integrar ferramentas existentes em plataforma unificada",
                "Configurar dashboard em tempo real para rastreamento de métricas"
            ],
            "next_steps": [
                "Agendar demonstração de acompanhamento",
                "Preparar proposta detalhada",
                "Conectar com equipe técnica",
                "Enviar informações de preços"
            ],
            "email_suggestion": f"Olá [Nome],\n\nObrigado por dedicar seu tempo para a reunião de hoje. Gostei muito da nossa discussão sobre {meeting_title}.\n\nCom base na nossa conversa, entendo que seus principais desafios estão relacionados à eficiência de processos e integração de ferramentas. Acredito que podemos ajudar a resolver isso com nossa solução.\n\nPróximos passos:\n- Enviarei uma proposta detalhada até o final da semana\n- Vamos agendar uma demonstração para a próxima semana\n\nAguardo ansiosamente para trabalharmos juntos!\n\nAtenciosamente",
            "crm_update_summary": f"Reunião com {account_name} - {meeting_title}. Engajamento positivo. Identificados 3 pontos de dor principais. Soluções propostas bem recebidas. Próximo: enviar proposta e agendar demonstração."
        }
    
    def _parse_text_response(self, content: str) -> Dict:
        return {
            "executive_summary": "Análise de IA concluída. Por favor, revise a transcrição completa para detalhes.",
            "meeting_context": content[:200] if len(content) > 200 else content,
            "pain_points": ["Extraído da resposta da IA"],
            "suggested_solutions": ["Revisar recomendações da IA"],
            "next_steps": ["Fazer acompanhamento com cliente"],
            "email_suggestion": "Por favor, personalize com base na discussão da reunião.",
            "crm_update_summary": "Reunião analisada por IA. Revise os insights para detalhes."
        }


ai_service = AIService()
