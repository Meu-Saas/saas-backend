PROMPT_VERSION = "1.0.0"

FOLLOWUP_EMAIL_SYSTEM = """Você é um especialista em comunicação de vendas B2B.
Sua função é gerar emails de follow-up profissionais, personalizados e efetivos.
O tom deve ser profissional mas não robótico, demonstrando valor e próximos passos claros."""

FOLLOWUP_EMAIL_PROMPT = """Gere um email de follow-up baseado no contexto abaixo.

CONTEXTO DA REUNIÃO:
- Data: {meeting_date}
- Participantes: {participants}
- Resumo: {meeting_summary}

PONTOS PRINCIPAIS DISCUTIDOS:
{key_points}

COMPROMISSOS ASSUMIDOS:
{commitments}

PRÓXIMOS PASSOS ACORDADOS:
{next_steps}

INFORMAÇÕES DO REMETENTE:
- Nome: {sender_name}
- Cargo: {sender_title}
- Empresa: {sender_company}

DESTINATÁRIO PRINCIPAL:
- Nome: {recipient_name}
- Cargo: {recipient_title}

Forneça o email no seguinte formato JSON:
{{
    "subject": "Assunto do email",
    "greeting": "Saudação personalizada",
    "opening": "Parágrafo de abertura agradecendo e contextualizando",
    "summary_section": "Resumo dos pontos principais discutidos",
    "commitments_section": "Seção listando compromissos e responsáveis",
    "next_steps_section": "Seção com próximos passos e prazos",
    "value_reinforcement": "Parágrafo reforçando valor e benefícios",
    "call_to_action": "Chamada para ação clara",
    "closing": "Fechamento profissional",
    "signature": "Assinatura",
    "full_email": "Email completo formatado",
    "tone": "professional|friendly|formal",
    "estimated_read_time": "Tempo estimado de leitura"
}}"""
