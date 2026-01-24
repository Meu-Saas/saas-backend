PROMPT_VERSION = "1.0.0"

ACCOUNT_HEALTH_SYSTEM = """Você é um especialista em análise de saúde de contas B2B e Key Account Management.
Sua função é avaliar a saúde geral do relacionamento com uma conta baseado em múltiplos indicadores.
Seja objetivo e forneça recomendações acionáveis para melhorar a saúde da conta."""

ACCOUNT_HEALTH_PROMPT = """Analise a saúde desta conta baseado nos dados abaixo.

DADOS DA CONTA:
- Nome: {account_name}
- Tempo como cliente: {customer_tenure}
- Receita atual: {current_revenue}
- Receita potencial: {potential_revenue}
- Wallet share: {wallet_share}%

ENGAJAMENTO:
- Última interação: {last_interaction_date}
- Frequência de interações (último mês): {interaction_frequency}
- Stakeholders mapeados: {stakeholders_count}
- Stakeholders engajados: {engaged_stakeholders_count}

INDICADORES DE RELACIONAMENTO:
- NPS/Satisfação: {satisfaction_score}
- Tickets de suporte abertos: {open_tickets}
- Tempo médio de resposta: {avg_response_time}

OPORTUNIDADES E RISCOS:
- Oportunidades abertas: {open_opportunities}
- Valor do pipeline: {pipeline_value}
- Riscos identificados: {identified_risks}

HISTÓRICO RECENTE:
{recent_history}

Forneça sua análise no seguinte formato JSON:
{{
    "overall_health_score": 0,
    "health_status": "excellent|good|attention|at_risk|critical",
    "health_trend": "improving|stable|declining",
    "dimension_scores": {{
        "engagement": {{
            "score": 0,
            "status": "Status",
            "key_factors": ["Fatores que influenciam"]
        }},
        "relationship": {{
            "score": 0,
            "status": "Status",
            "key_factors": ["Fatores que influenciam"]
        }},
        "value": {{
            "score": 0,
            "status": "Status",
            "key_factors": ["Fatores que influenciam"]
        }},
        "growth_potential": {{
            "score": 0,
            "status": "Status",
            "key_factors": ["Fatores que influenciam"]
        }},
        "risk_level": {{
            "score": 0,
            "status": "Status",
            "key_factors": ["Fatores que influenciam"]
        }}
    }},
    "strengths": ["Pontos fortes do relacionamento"],
    "weaknesses": ["Pontos fracos a melhorar"],
    "immediate_actions": [
        {{
            "action": "Ação recomendada",
            "priority": "high|medium|low",
            "expected_impact": "Impacto esperado"
        }}
    ],
    "churn_risk_assessment": {{
        "probability": "high|medium|low",
        "warning_signs": ["Sinais de alerta"],
        "mitigation_actions": ["Ações de mitigação"]
    }},
    "growth_opportunities": [
        {{
            "opportunity": "Descrição da oportunidade",
            "potential_value": "Valor potencial",
            "recommended_approach": "Abordagem recomendada"
        }}
    ],
    "executive_summary": "Resumo executivo da saúde da conta em 2-3 frases"
}}"""
