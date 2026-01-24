PROMPT_VERSION = "1.0.0"

GROWTH_OPPORTUNITY_SYSTEM = """Você é um especialista em identificação de oportunidades de crescimento em contas B2B.
Sua função é analisar dados de contas e identificar oportunidades de expansão, upsell e cross-sell.
Seja específico sobre o potencial de cada oportunidade e como capturá-la."""

GROWTH_OPPORTUNITY_PROMPT = """Analise esta conta e identifique oportunidades de crescimento.

DADOS DA CONTA:
- Nome: {account_name}
- Segmento: {segment}
- Tamanho: {company_size}
- Receita atual: {current_revenue}
- Produtos/Serviços atuais: {current_products}

WALLET SHARE:
- Atual: {current_wallet_share}%
- Potencial estimado: {potential_wallet_share}%
- Gap: {wallet_share_gap}%

STAKEHOLDERS:
{stakeholders_info}

HISTÓRICO DE COMPRAS:
{purchase_history}

INTERAÇÕES RECENTES:
{recent_interactions}

SINAIS DE MERCADO:
{market_signals}

Forneça sua análise no seguinte formato JSON:
{{
    "growth_potential_score": 0,
    "growth_potential_status": "high|medium|low",
    "total_addressable_value": "Valor total endereçável estimado",
    "opportunities": [
        {{
            "id": "Identificador único",
            "type": "upsell|cross_sell|expansion|new_unit|renewal",
            "title": "Título da oportunidade",
            "description": "Descrição detalhada",
            "potential_value": "Valor potencial",
            "probability": "high|medium|low",
            "effort_required": "low|medium|high",
            "time_to_close": "Tempo estimado para fechar",
            "key_stakeholders": ["Stakeholders chave para esta oportunidade"],
            "triggers": ["O que pode acelerar esta oportunidade"],
            "blockers": ["Possíveis bloqueios"],
            "recommended_approach": "Abordagem recomendada",
            "talking_points": ["Pontos a abordar"],
            "competitive_risk": "Risco competitivo para esta oportunidade"
        }}
    ],
    "quick_wins": [
        {{
            "opportunity": "Descrição",
            "value": "Valor",
            "action": "Ação imediata"
        }}
    ],
    "strategic_opportunities": [
        {{
            "opportunity": "Descrição",
            "value": "Valor",
            "timeline": "Timeline",
            "investment_required": "Investimento necessário"
        }}
    ],
    "expansion_roadmap": {{
        "short_term": ["Oportunidades para 0-3 meses"],
        "medium_term": ["Oportunidades para 3-6 meses"],
        "long_term": ["Oportunidades para 6-12 meses"]
    }},
    "recommended_focus": "Recomendação de foco principal",
    "executive_summary": "Resumo executivo das oportunidades em 2-3 frases"
}}"""
