# SpamWatch MCP

Cansado de vasculhar o spam só para achar os e-mails que importam? O SpamWatch reúne todas as suas caixas de e-mail em uma só visão, bloqueia spam com regras curinga simples e resgata as oportunidades genuínas escondidas na pasta de spam. Também disponível em: https://spamwatch.lovable.app

## Instalação
```
python -m venv .venv
.venv\Scripts\activate        # Windows (Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
mcp dev server.py            # abre o MCP Inspector para testar as ferramentas
```

## Configuração no Claude Desktop
```
{"mcpServers": {"spamwatch": {"command": "/CAMINHO/COMPLETO/.venv/bin/python", "args": ["/CAMINHO/COMPLETO/server.py"]}}}
```
No Windows, use `...\\.venv\\Scripts\\python.exe` e barras duplas no JSON. No Claude Code: `claude mcp add --transport stdio spamwatch -- CAMINHO_DO_PYTHON CAMINHO_DO_server.py`.

## Ferramentas
listar_caixas, caixa_unificada, adicionar_regra, listar_regras, excluir_regra, testar_regra, aplicar_regras, encontrar_oportunidades, resgatar_mensagem, relatorio_spam. Prompt: resumo_diario.

## Curingas
`*` = qualquer texto, `?` = um caractere, sem diferenciar maiúsculas de minúsculas. Campos: de, assunto, corpo. Ações: bloquear, permitir. Regras `permitir` vencem as de `bloquear`.
Exemplos: `*@*.biz` (campo de), `*dinheiro grátis*` (campo assunto).

## Dados
Os dados de demonstração estão em data/caixas.json (2 caixas). Para e-mails reais, troque o carregamento por IMAP ou API do Gmail.

## Prompts de exemplo
Veja prompts_e_respostas.md. Exemplos:
1. "Mostre a pasta de spam de todas as minhas caixas."
2. "Teste uma regra que bloqueie todos os remetentes .biz e adicione-a se atingir só spam."
3. "Aplique minhas regras e me dê o resumo diário."
4. "Encontre oportunidades reais no meu spam e resgate o convite para palestra."
