"""Assistente de documentos: responde só com o que está nos arquivos de uma pasta e diz de onde veio.

Fala com qualquer API compatível com OpenAI (nuvem ou modelo local). Só biblioteca padrão.
"""
import argparse
import json
import os
import re
import sys
import unicodedata
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path

NAO_ACHEI = "Não encontrei isso nos documentos."
EXTENSOES = {".md", ".txt"}
PALAVRAS_VAZIAS = {
    "para", "pra", "como", "faco", "qual", "quais", "que", "uma", "uns", "com", "dos", "das", "por", "nos", "nas",
    "tem", "seu", "sua", "mais", "sobre", "isso", "esse", "essa", "onde", "quando", "quem", "the", "and", "are",
}
SISTEMA = (
    "Você responde perguntas usando SOMENTE os trechos fornecidos. "
    "Cite o arquivo de onde tirou cada informação, entre colchetes, como [arquivo.md]. "
    "Se os trechos não trazem a resposta, diga exatamente: Não encontrei isso nos documentos."
)


@dataclass
class Trecho:
    arquivo: str
    texto: str


def carregar(pasta) -> list[Trecho]:
    trechos = []
    for caminho in sorted(Path(pasta).iterdir()):
        if caminho.is_file() and caminho.suffix.lower() in EXTENSOES:
            for paragrafo in re.split(r"\n\s*\n", caminho.read_text(encoding="utf-8")):
                if paragrafo.strip():
                    trechos.append(Trecho(caminho.name, paragrafo.strip()))
    if not trechos:
        raise ValueError(f"Nenhum documento (.md ou .txt) em {pasta}")
    return trechos


def _raizes(texto: str) -> set[str]:
    """Palavras sem acento e maiúscula, cortadas nas 5 primeiras letras (devolver ~ devolução)."""
    sem_acento = "".join(c for c in unicodedata.normalize("NFD", texto.lower()) if not unicodedata.combining(c))
    palavras = re.findall(r"[a-z0-9]+", sem_acento)
    return {p[:5] for p in palavras if len(p) >= 3 and p not in PALAVRAS_VAZIAS}


def buscar(trechos: list[Trecho], pergunta: str, k: int = 3) -> list[Trecho]:
    alvo = _raizes(pergunta)
    pontuados = [(len(alvo & _raizes(t.texto)), -i, t) for i, t in enumerate(trechos)]
    melhores = sorted((p for p in pontuados if p[0] > 0), key=lambda p: (p[0], p[1]), reverse=True)
    return [t for _, _, t in melhores[:k]]


def montar_mensagens(pergunta: str, trechos: list[Trecho]) -> list[dict]:
    corpo = "\n\n".join(f"[{t.arquivo}]\n{t.texto}" for t in trechos)
    return [
        {"role": "system", "content": SISTEMA},
        {"role": "user", "content": f"Trechos:\n\n{corpo}\n\nPergunta: {pergunta}"},
    ]


def montar_requisicao(base_url: str, modelo: str, mensagens: list[dict], chave) -> urllib.request.Request:
    cabecalhos = {"Content-Type": "application/json"}
    if chave:
        cabecalhos["Authorization"] = f"Bearer {chave}"
    corpo = json.dumps({"model": modelo, "messages": mensagens, "temperature": 0}).encode("utf-8")
    return urllib.request.Request(f"{base_url.rstrip('/')}/chat/completions", data=corpo,
                                  headers=cabecalhos, method="POST")


def chamar_modelo(requisicao: urllib.request.Request, base_url: str) -> str:
    try:
        with urllib.request.urlopen(requisicao, timeout=120) as resposta:
            dados = json.loads(resposta.read())
        return dados["choices"][0]["message"]["content"].strip()
    except (urllib.error.URLError, TimeoutError, OSError):
        raise RuntimeError(f"Não consegui falar com o modelo em {base_url}") from None
    except (KeyError, IndexError, ValueError):
        raise RuntimeError(f"Resposta inesperada do modelo em {base_url}") from None


def responder(pergunta: str, pasta, chamar, base_url: str, modelo: str, chave) -> tuple[str, list[str]]:
    achados = buscar(carregar(pasta), pergunta)
    if not achados:
        return NAO_ACHEI, []
    requisicao = montar_requisicao(base_url, modelo, montar_mensagens(pergunta, achados), chave)
    texto = chamar(requisicao, base_url)
    if texto.strip(' *_"\n.') == NAO_ACHEI.rstrip("."):
        return texto, []
    fontes = list(dict.fromkeys(t.arquivo for t in achados))
    return texto, fontes


def main(argv=None, chamar=None) -> int:
    parser = argparse.ArgumentParser(description="Responde perguntas com base nos documentos de uma pasta.")
    parser.add_argument("pergunta")
    parser.add_argument("--docs", default="docs_exemplo", help="pasta com arquivos .md e .txt")
    args = parser.parse_args(argv)
    base_url = os.environ.get("ASSISTENTE_BASE_URL", "http://127.0.0.1:8080/v1")
    modelo = os.environ.get("ASSISTENTE_MODELO", "qwen4")
    chave = os.environ.get("ASSISTENTE_API_KEY") or None
    try:
        texto, fontes = responder(args.pergunta, args.docs, chamar or chamar_modelo, base_url, modelo, chave)
    except (ValueError, RuntimeError) as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        return 1
    print(texto)
    if fontes:
        print(f"Fontes: {', '.join(fontes)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
