# Roteiro do vídeo (2 min) — quem grava é o Henrique

Grave a tela do terminal, na pasta `vitrine-assistente`, com fonte grande. Fale pausado. Versão em inglês entre parênteses, para o Upwork.

**0:00–0:15 — o problema.** "Toda empresa pequena responde as mesmas perguntas todo dia: prazo, troca, pagamento. Vou mostrar um assistente que responde só com os documentos da própria empresa." (EN: "Every small business answers the same questions daily. This assistant answers only from the company's own documents.")

**0:15–0:30 — os documentos.** Mostre a pasta `docs_exemplo` (3 arquivos de uma loja fictícia). "Estes são os documentos. A loja é inventada."

**0:30–1:00 — pergunta que existe.**
```powershell
python assistente_docs.py "Quanto tempo tenho para devolver um produto?" --docs docs_exemplo
```
Aponte a resposta e a linha `Fontes:`. "Ele diz de qual arquivo veio. O cliente pode conferir."

**1:00–1:20 — pergunta que não existe.**
```powershell
python assistente_docs.py "Vocês vendem sofá?" --docs docs_exemplo
```
"Quando a informação não está nos documentos, ele diz que não encontrou. Não inventa."

**1:20–1:45 — local ou nuvem.** Mostre as duas variáveis (`ASSISTENTE_BASE_URL`, `ASSISTENTE_MODELO`). "O mesmo assistente roda num modelo na máquina do cliente, sem mandar dado para fora, ou numa API na nuvem. Muda só o endereço."

**1:45–2:00 — fecho.** Mostre `python -m pytest -q` passando (12 testes). "Isto é uma demonstração. Para o seu negócio eu ligo aos seus documentos, e-mail ou planilha. Contato na descrição." (EN: "This is a demo. For your business I connect it to your documents, email or spreadsheets. Contact below.")

**Não mostre:** chave de API, caminhos com seu nome de usuário, outras pastas, o Nestor.
