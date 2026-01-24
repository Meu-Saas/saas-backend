PROMPT_VERSION = "1.0.0"

PAIN_POINTS_SYSTEM = """Você é um especialista em identificação de pontos de dor em vendas B2B.
Sua função é extrair e categorizar os problemas, desafios e frustrações mencionados por clientes.
Seja específico e identifique tanto dores explícitas quanto implícitas."""

PAIN_POINTS_PROMPT = """Analise o seguinte conteúdo e identifique todos os pontos de dor do cliente.

CONTEÚDO:
{content}

CONTEXTO DA CONTA:
- Segmento: {segment}
- Tamanho: {company_size}

Forneça sua análise no seguinte formato JSON:
{{
    "pain_points": [
        {{
            "id": "Identificador único (pain_1, pain_2, etc)",
            "title": "Título curto do ponto de dor",
            "description": "Descrição detalhada",
            "category": "operational|financial|strategic|technical|organizational",
            "severity": "critical|high|medium|low",
            "frequency": "constant|frequent|occasional|rare",
            "impact_areas": ["Áreas impactadas"],
            "root_cause": "Causa raiz identificada ou hipótese",
            "current_workaround": "Como o cliente lida atualmente",
            "quote": "Citação relevante do cliente se disponível",
            "solution_opportunity": "Como nossa solução pode ajudar"
        }}
    ],
    "pain_summary": {{
        "total_identified": 0,
        "critical_count": 0,
        "high_count": 0,
        "primary_category": "Categoria mais frequente",
        "urgency_assessment": "Avaliação geral de urgência"
    }},
    "recommended_approach": "Recomendação de abordagem baseada nos pontos de dor"
}}"""
