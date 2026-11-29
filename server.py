"""SpamWatch MCP - uma visão única das caixas de e-mail, regras curinga e resgate de oportunidades."""
import fnmatch, json, re
from pathlib import Path
try:
    from mcp.server.fastmcp import FastMCP
except ImportError:  # permite testar a lógica sem o SDK
    class FastMCP:
        def __init__(self, *a, **k): pass
        def tool(self):
            return lambda f: f
        prompt = tool
        def run(self): raise SystemExit("Instale o SDK: pip install mcp")

BASE = Path(__file__).parent
DATA = BASE / "data"
CAIXAS = DATA / "caixas.json"    # {"caixa": [mensagens]}
REGRAS = DATA / "regras.json"    # [{"id","padrao","campo","acao"}]
mcp = FastMCP("spamwatch")

TERMOS_OPORTUNIDADE = {
    "cliente": ["orçamento", "proposta", "projeto", "contratar", "seus serviços", "cotação", "quote", "budget"],
    "palestra": ["palestrante", "palestra", "convidar você para falar", "congresso", "conferência", "painel", "webinar", "keynote", "workshop"],
    "parceria": ["parceria", "colaboração", "colaborar", "integração", "revenda", "co-marketing", "partnership"],
}
TERMOS_SPAM = ["viagra", "loteria", "ganhador", "sorteio de cripto", "clique aqui agora", "dinheiro grátis", "100% grátis", "aja agora", "lottery", "free money"]


def _ler(p, padrao):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else padrao

def _gravar(p, obj):
    p.parent.mkdir(exist_ok=True)
    p.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")

def _todas():
    saida = []
    for caixa, msgs in _ler(CAIXAS, {}).items():
        for m in msgs:
            saida.append({**m, "caixa": caixa})
    return saida

def _casa(regra, m):
    valor = str(m.get(regra["campo"], "")).lower()
    return fnmatch.fnmatchcase(valor, regra["padrao"].lower())

def _pontuar(m):
    """Retorna (pontuação, categoria, motivos): quão provável é que o e-mail do spam seja legítimo."""
    texto = f'{m.get("assunto","")} {m.get("corpo","")}'.lower()
    pontos, motivos, melhor = 0, [], (0, None)
    for cat, termos in TERMOS_OPORTUNIDADE.items():
        achados = [t for t in termos if t in texto]
        if len(achados) > melhor[0]:
            melhor = (len(achados), cat)
        if achados:
            pontos += 2 * len(achados); motivos.append(f"palavras de {cat}: {', '.join(achados)}")
    if any(t in texto for t in TERMOS_SPAM):
        pontos -= 5; motivos.append("expressões típicas de spam")
    if m.get("responder_para_igual_remetente", True) is False:
        pontos -= 3; motivos.append("endereço de resposta diferente do remetente")
    if m.get("personalizado"):
        pontos += 3; motivos.append("cita seu nome ou empresa")
    if len(re.findall(r"https?://", texto)) > 3:
        pontos -= 2; motivos.append("muitos links")
    return pontos, melhor[1], motivos


@mcp.tool()
def listar_caixas() -> dict:
    """Lista as caixas de e-mail conectadas, com total de mensagens e quantidade na pasta de spam."""
    dados = _ler(CAIXAS, {})
    return {c: {"total": len(ms), "spam": sum(1 for m in ms if m.get("pasta") == "spam")} for c, ms in dados.items()}

@mcp.tool()
def caixa_unificada(pasta: str = "entrada", limite: int = 20) -> list:
    """Visão única de todas as caixas para uma pasta ('entrada' ou 'spam'), da mais recente para a mais antiga."""
    msgs = [m for m in _todas() if m.get("pasta") == pasta]
    msgs.sort(key=lambda m: m.get("data", ""), reverse=True)
    return [{k: m.get(k) for k in ("id", "caixa", "data", "de", "assunto")} for m in msgs[:limite]]

@mcp.tool()
def adicionar_regra(padrao: str, campo: str = "de", acao: str = "bloquear") -> dict:
    """Adiciona uma regra curinga. campo: de|assunto|corpo. acao: bloquear|permitir.
    Curingas: * (qualquer texto) e ? (um caractere). Exemplo: padrao='*@remedios-baratos.*', campo='de'."""
    if campo not in ("de", "assunto", "corpo"):
        return {"erro": "campo deve ser de, assunto ou corpo"}
    if acao not in ("bloquear", "permitir"):
        return {"erro": "acao deve ser bloquear ou permitir"}
    regras = _ler(REGRAS, [])
    regra = {"id": max([r["id"] for r in regras], default=0) + 1, "padrao": padrao, "campo": campo, "acao": acao}
    regras.append(regra); _gravar(REGRAS, regras)
    return regra

@mcp.tool()
def listar_regras() -> list:
    """Mostra todas as regras curinga."""
    return _ler(REGRAS, [])

@mcp.tool()
def excluir_regra(id_regra: int) -> dict:
    """Exclui uma regra pelo id."""
    regras = _ler(REGRAS, [])
    _gravar(REGRAS, [r for r in regras if r["id"] != id_regra])
    return {"excluida": id_regra}

@mcp.tool()
def testar_regra(padrao: str, campo: str = "de") -> dict:
    """Simulação: quais mensagens o padrão atingiria? Use antes de adicionar_regra."""
    r = {"padrao": padrao, "campo": campo}
    achadas = [m for m in _todas() if _casa(r, m)]
    return {"correspondencias": len(achadas), "exemplos": [f'{m["id"]} | {m["de"]} | {m["assunto"]}' for m in achadas[:5]]}

@mcp.tool()
def aplicar_regras() -> dict:
    """Aplica as regras às mensagens da entrada. 'permitir' vence 'bloquear'. Bloqueadas vão para o spam."""
    regras = _ler(REGRAS, [])
    dados = _ler(CAIXAS, {})
    movidas = []
    for msgs in dados.values():
        for m in msgs:
            if m.get("pasta") != "entrada":
                continue
            permitida = any(r["acao"] == "permitir" and _casa(r, m) for r in regras)
            bloqueada = any(r["acao"] == "bloquear" and _casa(r, m) for r in regras)
            if bloqueada and not permitida:
                m["pasta"] = "spam"; movidas.append(m["id"])
    _gravar(CAIXAS, dados)
    return {"movidas_para_spam": movidas, "quantidade": len(movidas)}

@mcp.tool()
def encontrar_oportunidades(pontuacao_minima: int = 3) -> list:
    """Varre as pastas de spam em busca de pedidos de clientes, convites para palestras e parcerias legítimos."""
    achadas = []
    for m in _todas():
        if m.get("pasta") != "spam":
            continue
        p, cat, porque = _pontuar(m)
        if p >= pontuacao_minima:
            achadas.append({"id": m["id"], "caixa": m["caixa"], "de": m["de"], "assunto": m["assunto"],
                            "categoria": cat, "pontuacao": p, "motivos": porque})
    return sorted(achadas, key=lambda x: -x["pontuacao"])

@mcp.tool()
def resgatar_mensagem(id_mensagem: str, criar_regra_permitir: bool = True) -> dict:
    """Move uma mensagem do spam para a entrada e, opcionalmente, coloca o remetente na lista de permitidos."""
    dados = _ler(CAIXAS, {})
    for msgs in dados.values():
        for m in msgs:
            if m["id"] == id_mensagem:
                m["pasta"] = "entrada"; _gravar(CAIXAS, dados)
                res = {"resgatada": id_mensagem, "de": m["de"]}
                if criar_regra_permitir:
                    res["regra"] = adicionar_regra(m["de"], "de", "permitir")
                return res
    return {"erro": "mensagem não encontrada"}

@mcp.tool()
def relatorio_spam() -> dict:
    """Resumo: spam por caixa, número de regras e candidatos a resgate."""
    spam = [m for m in _todas() if m.get("pasta") == "spam"]
    por = {}
    for m in spam: por[m["caixa"]] = por.get(m["caixa"], 0) + 1
    return {"total_spam": len(spam), "por_caixa": por, "regras": len(_ler(REGRAS, [])),
            "candidatos_a_resgate": len(encontrar_oportunidades())}

@mcp.prompt()
def resumo_diario() -> str:
    """Prompt: triagem matinal."""
    return ("Execute aplicar_regras, depois relatorio_spam e encontrar_oportunidades. Resuma o que foi bloqueado, "
            "liste os candidatos a resgate por categoria com os motivos e pergunte quais devo resgatar.")

if __name__ == "__main__":
    mcp.run()
