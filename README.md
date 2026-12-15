# Assistente de documentos / Document assistant

**PT** — Demo pequena: responde perguntas **usando só os documentos de uma pasta** e diz de qual arquivo veio cada resposta. Se a informação não está nos documentos, ele diz que não encontrou, em vez de inventar. Só biblioteca padrão do Python, sem instalar nada.

**EN** — A small demo: it answers questions **using only the documents in a folder** and tells you which file each answer came from. If the information isn't in the documents, it says so instead of guessing. Python standard library only, nothing to install.

Os documentos de `docs_exemplo/` são de uma loja fictícia. / The files in `docs_exemplo/` belong to a fictional shop.

## Como rodar / How to run

Funciona com qualquer API compatível com OpenAI. Troque só o endereço: / Works with any OpenAI-compatible API. Just change the address:

```powershell
# Modelo local (llama.cpp, Ollama, LM Studio...) / local model
$env:ASSISTENTE_BASE_URL = "http://127.0.0.1:8080/v1"
$env:ASSISTENTE_MODELO   = "qwen4"
python assistente_docs.py "Quanto tempo tenho para devolver um produto?" --docs docs_exemplo

# API na nuvem / cloud API (use a sua chave, nunca no código / your own key, never in code)
$env:ASSISTENTE_BASE_URL = "https://<endereço-da-api>/v1"
$env:ASSISTENTE_MODELO   = "<nome-do-modelo>"
$env:ASSISTENTE_API_KEY  = "<sua-chave>"
python assistente_docs.py "A loja aceita pagamento na entrega?" --docs docs_exemplo
```

Saída de exemplo (modelo local) / sample output (local model):

```text
Você pode devolver qualquer produto em até 7 dias corridos após o recebimento, desde que
esteja sem uso e na embalagem original [trocas.md].
Fontes: trocas.md
```

Se o terminal do Windows mostrar acentos errados, rode antes `$env:PYTHONUTF8 = 1`. / If accents look wrong on Windows, run `$env:PYTHONUTF8 = 1` first.

## O que ele faz / What it does
1. Lê os arquivos `.md` e `.txt` da pasta e divide em parágrafos.
2. Escolhe até 3 trechos mais parecidos com a pergunta (ignora acento e maiúscula).
3. Se nenhum trecho tem a ver com a pergunta, **nem chama o modelo**: responde "Não encontrei isso nos documentos."
4. Senão, manda ao modelo só esses trechos, pedindo para citar o arquivo.

## Limites (de propósito, é uma vitrine) / Limits
- A busca é por palavras em comum, sem embeddings: não entende sinônimos ("reembolso" não acha "devolução" se a palavra não aparece).
- Sem PDF ou Word, sem memória entre perguntas, sem interface web.
- A resposta é tão boa quanto o modelo usado. Em produção eu adicionaria avaliação com perguntas reais do cliente.

## Testes / Tests
```powershell
python -m pytest -q    # 12 testes, rodam sem rede e sem modelo / 12 tests, no network or model needed
```
