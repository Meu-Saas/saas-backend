# KAM CRM - Guia de Implantação

## Visão Geral

Este documento descreve como implantar o backend do KAM CRM com os novos recursos de IA, PostgreSQL e recuperação de senha.

## Pré-requisitos

1. **Conta Railway** - Para hospedar backend e PostgreSQL
2. **Chave OpenAI API** - Para análise de reuniões com IA
3. **Conta Resend** - Para envio de emails de recuperação de senha
4. **Domínio verificado** - Para envio de emails (ex: kamcrm.com.br)

## Configuração do Banco de Dados

### 1. Criar PostgreSQL no Railway

1. Acesse [Railway](https://railway.app)
2. Selecione seu projeto existente (saas-backend)
3. Clique em "New" → "Database" → "Add PostgreSQL"
4. Aguarde a criação do banco de dados
5. Copie a `DATABASE_URL` das variáveis de ambiente

### 2. Configurar Variáveis de Ambiente no Railway

Acesse o serviço backend no Railway e adicione as seguintes variáveis:

```bash
# Database
DATABASE_URL=postgresql://postgres:password@host:port/railway

# OpenAI
OPENAI_API_KEY=sk-your-key-here
OPENAI_MODEL=gpt-4o-mini
WHISPER_MODEL=whisper-1

# Email (Resend)
EMAIL_SENDER_ADDRESS=noreply@kamcrm.com.br
EMAIL_SENDER_KEY=re_your-key-here
EMAIL_SENDER_NAME=KAM CRM

# Frontend
FRONTEND_URL=https://kamcrm.com.br

# JWT
SECRET_KEY=use-openssl-rand-hex-32-to-generate
```

### 3. Deploy

O Railway fará deploy automático quando você fizer push para o repositório.

As migrações do banco de dados serão executadas automaticamente na inicialização.

## Novos Endpoints da API

### Autenticação

#### POST /auth/forgot-password
Solicita redefinição de senha.

**Request:**
```json
{
  "email": "usuario@exemplo.com"
}
```

**Response:** 200 OK (sempre, para evitar enumeração de usuários)
```json
{
  "message": "Se o email existir em nossa base, você receberá instruções para redefinir sua senha"
}
```

#### POST /auth/reset-password
Redefine senha com token.

**Request:**
```json
{
  "token": "eyJhbGciOiJIUzI1NiIs...",
  "new_password": "nova_senha_123"
}
```

**Response:** 200 OK
```json
{
  "message": "Senha redefinida com sucesso"
}
```

### Reuniões com IA

#### POST /meetings/analyze
Cria reunião e analisa com IA (aceita áudio ou texto).

**Request (multipart/form-data):**
- `title` (string, obrigatório): Título da reunião
- `meeting_date` (string ISO, obrigatório): Data da reunião
- `account_id` (int, opcional): ID da conta relacionada
- `transcript_text` (string, opcional): Transcrição em texto
- `audio_file` (file, opcional): Arquivo de áudio (.mp3, .wav, .m4a, .ogg)

**Nota:** Forneça `transcript_text` OU `audio_file`, não ambos.

**Response:** 201 Created
```json
{
  "id": 1,
  "user_id": 1,
  "account_id": 5,
  "title": "Reunião de Discovery - Cliente X",
  "meeting_date": "2025-11-11T14:00:00Z",
  "transcript_text": "Transcrição da reunião...",
  "executive_summary": "Resumo executivo gerado pela IA...",
  "context": "Contexto identificado...",
  "pain_points": "Pontos de dor do cliente...",
  "opportunities": "Oportunidades identificadas...",
  "suggested_solutions": "Soluções sugeridas...",
  "next_steps": "Próximos passos recomendados...",
  "email_suggestion": "Sugestão de email de follow-up...",
  "analysis_status": "processing",
  "created_at": "2025-11-11T14:05:00Z"
}
```

**Status de Análise:**
- `pending`: Aguardando processamento
- `processing`: Análise em andamento
- `completed`: Análise concluída
- `failed`: Erro na análise

#### GET /meetings
Lista todas as reuniões do usuário.

#### GET /meetings/{meeting_id}
Obtém detalhes de uma reunião específica.

#### DELETE /meetings/{meeting_id}
Deleta uma reunião.

## Limites e Restrições

- **Tamanho máximo de upload:** 5 MB
- **Formatos de áudio aceitos:** .mp3, .wav, .m4a, .ogg
- **Tempo de expiração do token de reset:** 15 minutos
- **Conexões simultâneas ao banco:** 5 (pool máximo)

## Custos Estimados

### Railway (Backend + PostgreSQL)
- **Plano gratuito:** $5 de crédito/mês
- **Uso estimado:** ~$3-5/mês para 50 usuários simultâneos

### OpenAI
- **Whisper (transcrição):** $0.006/minuto de áudio
- **GPT-4o-mini (análise):** $0.15/1M tokens de entrada, $0.60/1M tokens de saída
- **Uso estimado:** ~$10-20/mês para 100 reuniões/mês

### Resend (Email)
- **Plano gratuito:** 100 emails/dia, 3.000 emails/mês
- **Uso estimado:** Gratuito para MVP

**Total estimado:** $13-25/mês para 50 usuários ativos

## Monitoramento

### Logs no Railway

Acesse os logs em tempo real:
1. Vá para o serviço backend no Railway
2. Clique em "Deployments"
3. Selecione o deployment ativo
4. Visualize os logs

### Métricas Importantes

- Tempo de resposta da análise de IA (meta: <10s)
- Taxa de sucesso das transcrições
- Taxa de entrega de emails
- Uso de conexões do pool de banco de dados

## Troubleshooting

### Erro: "Database pool not initialized"
- Verifique se `DATABASE_URL` está configurada corretamente
- Confirme que o PostgreSQL está rodando no Railway

### Erro: "OpenAI API key not configured"
- Adicione `OPENAI_API_KEY` nas variáveis de ambiente
- Reinicie o serviço no Railway

### Emails não estão sendo enviados
- Verifique `EMAIL_SENDER_KEY` e `EMAIL_SENDER_ADDRESS`
- Confirme que o domínio está verificado no Resend
- Verifique os logs para erros de API

### Análise de IA muito lenta
- Verifique se está usando `gpt-4o-mini` (mais rápido e barato)
- Considere implementar fila de processamento para áudios grandes
- Monitore latência da API OpenAI

## Segurança

### Boas Práticas Implementadas

1. **Prevenção de enumeração de usuários:** Endpoint de forgot-password sempre retorna 200
2. **Tokens de reset de uso único:** Tokens são marcados como usados após redefinição
3. **Expiração de tokens:** Tokens expiram em 15 minutos
4. **Validação de email:** Usa Pydantic EmailStr para validação RFC-5322
5. **Rate limiting:** Implementado via slowapi (configurar conforme necessário)
6. **Hashing de senhas:** pbkdf2_sha256 via passlib

### Recomendações Adicionais

1. Configure rate limiting no Railway ou use Cloudflare
2. Monitore tentativas de login falhadas
3. Implemente 2FA para usuários administrativos
4. Faça backup regular do PostgreSQL
5. Rotacione `SECRET_KEY` periodicamente

## Próximos Passos

1. ✅ Deploy do backend com PostgreSQL
2. ⏳ Configurar domínio customizado (kamcrm.com.br)
3. ⏳ Atualizar frontend com novos recursos
4. ⏳ Testes de carga com 50 usuários simultâneos
5. ⏳ Configurar monitoramento e alertas
