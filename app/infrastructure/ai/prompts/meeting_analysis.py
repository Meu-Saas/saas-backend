PROMPT_VERSION = "1.0.0"

MEETING_ANALYSIS_SYSTEM = """Você é um especialista em análise de reuniões de vendas B2B e Key Account Management.
Sua função é extrair insights acionáveis de transcrições de reuniões para ajudar vendedores a executar melhor suas estratégias de conta.
Seja específico, objetivo e focado em ações práticas.
Responda sempre em português brasileiro."""

MEETING_ANALYSIS_PROMPT = """Analise a seguinte transcrição de reunião e forneça uma análise estruturada.

CONTEXTO DA CONTA:
- Nome da conta: {account_name}
- Segmento: {segment}
- Status atual: {status}
- Objetivo principal: {main_objective}

TRANSCRIÇÃO:
{transcript}

Forneça sua análise no seguinte formato JSON:
{{
    "executive_summary": "Resumo executivo da reunião em 2-3 frases",
    "meeting_context": "Contexto e objetivo da reunião identificado",
    "key_topics_discussed": ["Lista de tópicos principais discutidos"],
    "pain_points": [
        {{
            "description": "Descrição do ponto de dor",
            "severity": "high|medium|low",
            "stakeholder": "Nome do stakeholder que mencionou"
        }}
    ],
    "opportunities": [
        {{
            "description": "Descrição da oportunidade",
            "potential_value": "Valor potencial estimado ou 'a definir'",
            "next_action": "Próxima ação para capturar"
        }}
    ],
    "stakeholder_insights": [
        {{
            "name": "Nome do stakeholder",
            "role": "Papel identificado",
            "sentiment": "positive|neutral|negative",
            "key_interests": ["Interesses identificados"],
            "concerns": ["Preocupações identificadas"]
        }}
    ],
    "competitive_mentions": [
        {{
            "competitor": "Nome do concorrente",
            "context": "Contexto da menção",
            "threat_level": "high|medium|low"
        }}
    ],
    "commitments_made": [
        {{
            "by": "Quem fez o compromisso",
            "commitment": "Descrição do compromisso",
            "deadline": "Prazo mencionado ou 'não especificado'"
        }}
    ],
    "next_steps": [
        {{
            "action": "Descrição da ação",
            "owner": "Responsável sugerido",
            "priority": "high|medium|low",
            "deadline_suggestion": "Sugestão de prazo"
        }}
    ],
    "risk_signals": ["Sinais de risco identificados na reunião"],
    "relationship_health_indicator": "improving|stable|declining",
    "follow_up_urgency": "immediate|within_week|within_month"
}}

Seja específico e baseie-se apenas no conteúdo da transcrição."""
