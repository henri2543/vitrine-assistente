# Assistente de documentos (vitrine)

Demo pequena que responde perguntas usando só os documentos de uma pasta e diz de qual arquivo veio cada resposta. Roda com qualquer API compatível com OpenAI: na nuvem (variante 1A) ou num modelo local (variante 1B), trocando só o endereço.

## Fora do escopo
- Interface web, WhatsApp, upload, banco vetorial, PDF e Word.
- Memória entre perguntas.
- Qualquer dado real: os documentos de exemplo são fictícios.

## Critérios de aceite
1. **Carregar:** lê os arquivos `.md` e `.txt` da pasta (só o primeiro nível) e divide cada um em parágrafos (separados por linha em branco). Ignora outros tipos. Pasta sem nenhum documento → `ValueError` com "Nenhum documento".
2. **Buscar:** devolve até 3 trechos, do mais ao menos relevante, ignorando maiúsculas e acentos. Palavras da mesma raiz casam (as 5 primeiras letras): "devolver" acha "devolução".
3. **Sem resposta nos documentos:** se nenhum termo da pergunta aparece em nenhum trecho, `responder` NÃO chama o modelo e devolve o texto "Não encontrei isso nos documentos." com fontes vazias.
4. **Prompt:** a mensagem de sistema manda responder só com os trechos, citar o arquivo entre colchetes e dizer que não achou quando faltar. A mensagem do usuário traz cada trecho com o nome do arquivo e depois a pergunta.
5. **Requisição:** `POST <base_url>/chat/completions`, JSON com `model`, `messages` e `temperature` 0. O cabeçalho `Authorization` só existe quando há chave.
6. **Resposta:** `responder` devolve `(texto, fontes)`, com os arquivos de origem sem repetição, na ordem em que aparecem. Se o modelo responder só a frase de "não encontrei", as fontes vêm vazias. Se a rede falhar, levanta `RuntimeError("Não consegui falar com o modelo em <base_url>")`, e a chave nunca aparece nessa mensagem.
7. **Linha de comando:** `python assistente_docs.py "pergunta" --docs pasta` imprime a resposta e depois `Fontes: a.md, b.md`. Lê `ASSISTENTE_BASE_URL` (padrão `http://127.0.0.1:8080/v1`), `ASSISTENTE_MODELO` (padrão `qwen4`) e `ASSISTENTE_API_KEY` (opcional).

## Interface que os testes usam
`carregar(pasta) -> list[Trecho]` · `buscar(trechos, pergunta, k=3) -> list[Trecho]` · `montar_mensagens(pergunta, trechos) -> list[dict]` · `montar_requisicao(base_url, modelo, mensagens, chave) -> urllib.request.Request` · `chamar_modelo(requisicao, base_url) -> str` · `responder(pergunta, pasta, chamar, base_url, modelo, chave) -> (str, list[str])` · `main(argv, chamar=None) -> int`. `Trecho` tem `arquivo` e `texto`.
