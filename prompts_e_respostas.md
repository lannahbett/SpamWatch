# Prompts de utilização, perguntas e respostas

Saídas reais das ferramentas do servidor SpamWatch, executadas sobre os dados de demonstração (`data/caixas.json`). No Claude, cada prompt aciona as ferramentas indicadas e o assistente resume o resultado em linguagem natural.

## 1. Prompt
> Mostre a pasta de spam de todas as minhas caixas.

- `listar_caixas()` → trabalho@empresa.com.br: 4 mensagens, 2 em spam; freelance@gmail.com: 3 mensagens, 1 em spam... (resultado real abaixo)

```json
listar_caixas() = {"trabalho@empresa.com.br": {"total": 4, "spam": 2}, "freelance@gmail.com": {"total": 3, "spam": 2}}
caixa_unificada(pasta='spam') = [
  {"id": "f1", "caixa": "freelance@gmail.com", "data": "2026-11-26", "de": "marcos@acme-varejo.com.br", "assunto": "Pedido de orçamento: projeto de site"},
  {"id": "t3", "caixa": "trabalho@empresa.com.br", "data": "2026-11-25", "de": "ana@congressotech.com.br", "assunto": "Convite para palestra no Congresso Tech Budapeste"},
  {"id": "t4", "caixa": "trabalho@empresa.com.br", "data": "2026-11-24", "de": "premio@loteria-premio.xyz", "assunto": "Você é o ganhador!"},
  {"id": "f2", "caixa": "freelance@gmail.com", "data": "2026-11-23", "de": "lea@startup.io", "assunto": "Ideia de parceria"}
]
```

## 2. Prompt
> Teste uma regra que bloqueie todos os remetentes .biz e adicione-a se atingir só spam.

```json
testar_regra('*@*.biz', 'de') = {"correspondencias": 1, "exemplos": ["t1 | promo@remedios-baratos.biz | 100% grátis viagra aja agora"]}
adicionar_regra('*@*.biz', 'de', 'bloquear') = {"id": 1, "padrao": "*@*.biz", "campo": "de", "acao": "bloquear"}
adicionar_regra('*@*.top', 'de', 'bloquear') = {"id": 2, "padrao": "*@*.top", "campo": "de", "acao": "bloquear"}
```

## 3. Prompt
> Aplique minhas regras e me dê o resumo diário.

```json
aplicar_regras() = {"movidas_para_spam": ["t1", "f3"], "quantidade": 2}
relatorio_spam() = {"total_spam": 6, "por_caixa": {"trabalho@empresa.com.br": 3, "freelance@gmail.com": 3}, "regras": 2, "candidatos_a_resgate": 3}
```

## 4. Prompt
> Encontre oportunidades reais no meu spam e resgate o convite para palestra.

```json
encontrar_oportunidades() = [
  {"id": "t3", "de": "ana@congressotech.com.br", "categoria": "palestra", "pontuacao": 15, "motivos": ["palavras de palestra: palestrante, palestra, convidar você para falar, congresso, conferência, painel", "cita seu nome ou empresa"]},
  {"id": "f1", "de": "marcos@acme-varejo.com.br", "categoria": "cliente", "pontuacao": 11, "motivos": ["palavras de cliente: orçamento, proposta, projeto, seus serviços", "cita seu nome ou empresa"]},
  {"id": "f2", "de": "lea@startup.io", "categoria": "parceria", "pontuacao": 7, "motivos": ["palavras de parceria: parceria, integração", "cita seu nome ou empresa"]}
]
resgatar_mensagem('t3') = {"resgatada": "t3", "de": "ana@congressotech.com.br", "regra": {"id": 3, "padrao": "ana@congressotech.com.br", "campo": "de", "acao": "permitir"}}
```
