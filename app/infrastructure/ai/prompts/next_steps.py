PROMPT_VERSION = "1.0.0"

NEXT_STEPS_SYSTEM = """Você é um especialista em planejamento de ações de vendas B2B e Key Account Management.
Sua função é gerar próximos passos acionáveis, específicos e priorizados baseados no contexto da conta e interações recentes.
Foque em ações que movam a conta para o próximo estágio do relacionamento."""

NEXT_STEPS_PROMPT = """Baseado no contexto abaixo, gere os próximos passos recomendados para esta conta.

CONTEXTO DA CONTA:
- Nome: {account_name}
- Fase atual: {current_phase}
- Objetivo principal: {main_objective}
- Saúde do relacionamento: {relationship_health}

ÚLTIMA INTERAÇÃO:
{last_interaction_summary}

STAKEHOLDERS MAPEADOS:
{stakeholders_summary}

RISCOS IDENTIFICADOS:
{risks_summary}

OPORTUNIDADES ABERTAS:
{opportunities_summary}

Forneça os próximos passos no seguinte formato JSON:
{{
    "next_steps": [
        {{
            "id": "Identificador único (step_1, step_2, etc)",
            "action": "Descrição clara e específica da ação",
            "objective": "Objetivo desta ação",
            "type": "meeting|call|email|internal|document|proposal",
            "priority": "critical|high|medium|low",
            "effort": "low|medium|high",
            "impact": "low|medium|high",
            "target_stakeholder": "Stakeholder alvo ou 'interno'",
            "suggested_deadline": "Prazo sugerido (ex: '3 dias', '1 semana')",
            "success_criteria": "Como saber se a ação foi bem sucedida",
            "dependencies": ["Dependências para executar"],
            "talking_points": ["Pontos a abordar se aplicável"],
            "risk_if_delayed": "Risco de não executar no prazo"
        }}
    ],
    "execution_sequence": ["step_1", "step_2"],
    "quick_wins": ["Ações de baixo esforço e alto impacto"],
    "strategic_moves": ["Ações de alto impacto para médio prazo"],
    "weekly_focus": "Foco principal para esta semana",
    "blockers_to_address": ["Bloqueios que precisam ser resolvidos primeiro"]
}}"""
