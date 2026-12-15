"""Números = critérios de aceite do SPEC.md."""
import io
import json
import urllib.error

import pytest

import assistente_docs as ad


@pytest.fixture
def pasta(tmp_path):
    (tmp_path / "trocas.md").write_text(
        "# Trocas\n\nPara devolver um produto, você tem 7 dias após o recebimento.\n\n"
        "O frete da devolução é por conta da loja.", encoding="utf-8")
    (tmp_path / "entrega.txt").write_text(
        "O prazo de entrega é de 5 dias úteis.\n\nEntregamos em todo o Brasil.", encoding="utf-8")
    (tmp_path / "foto.png").write_bytes(b"\x89PNG")
    return tmp_path


def test_carregar_le_md_e_txt_e_divide_em_paragrafos(pasta):  # 1
    trechos = ad.carregar(pasta)
    assert {t.arquivo for t in trechos} == {"trocas.md", "entrega.txt"}
    assert len([t for t in trechos if t.arquivo == "entrega.txt"]) == 2
    assert all(t.texto.strip() for t in trechos)


def test_carregar_pasta_sem_documentos(tmp_path):  # 1
    (tmp_path / "x.png").write_bytes(b"x")
    with pytest.raises(ValueError, match="Nenhum documento"):
        ad.carregar(tmp_path)


def test_buscar_acha_pela_raiz_sem_acento_e_ordena(pasta):  # 2
    achados = ad.buscar(ad.carregar(pasta), "Como faço pra DEVOLVER um produto?")
    assert achados[0].arquivo == "trocas.md"
    assert "7 dias" in achados[0].texto
    assert len(achados) <= 3


def test_buscar_limita_a_tres(tmp_path):  # 2
    (tmp_path / "a.txt").write_text("\n\n".join(f"preço do plano {i}" for i in range(6)), encoding="utf-8")
    assert len(ad.buscar(ad.carregar(tmp_path), "preço do plano")) == 3


def test_sem_termo_em_comum_nao_chama_o_modelo(pasta):  # 3
    chamadas = []
    texto, fontes = ad.responder("qual a cor do cavalo branco de napoleão?", pasta,
                                 chamar=lambda req, base_url: chamadas.append(req) or "x",
                                 base_url="http://x/v1", modelo="m", chave=None)
    assert texto == "Não encontrei isso nos documentos."
    assert fontes == []
    assert chamadas == []


def test_prompt_manda_citar_e_traz_os_trechos(pasta):  # 4
    trechos = ad.buscar(ad.carregar(pasta), "prazo de entrega")
    msgs = ad.montar_mensagens("Qual o prazo de entrega?", trechos)
    assert msgs[0]["role"] == "system"
    assert "colchetes" in msgs[0]["content"] and "Não encontrei" in msgs[0]["content"]
    assert msgs[1]["role"] == "user"
    assert "[entrega.txt]" in msgs[1]["content"]
    assert "5 dias úteis" in msgs[1]["content"]
    assert msgs[1]["content"].rstrip().endswith("Qual o prazo de entrega?")


def test_requisicao_com_chave():  # 5
    req = ad.montar_requisicao("http://h/v1", "qwen4", [{"role": "user", "content": "oi"}], "SEGREDO")
    assert req.get_method() == "POST"
    assert req.full_url == "http://h/v1/chat/completions"
    corpo = json.loads(req.data)
    assert corpo["model"] == "qwen4" and corpo["temperature"] == 0 and corpo["messages"][0]["content"] == "oi"
    assert req.get_header("Authorization") == "Bearer SEGREDO"


def test_requisicao_sem_chave_nao_tem_authorization():  # 5
    req = ad.montar_requisicao("http://h/v1/", "m", [], None)
    assert req.full_url == "http://h/v1/chat/completions"
    assert req.get_header("Authorization") is None


def test_responder_devolve_texto_e_fontes_sem_repetir(pasta):  # 6
    texto, fontes = ad.responder("devolver produto frete devolução", pasta,
                                 chamar=lambda req, base_url: "Você tem 7 dias [trocas.md].",
                                 base_url="http://x/v1", modelo="m", chave=None)
    assert texto == "Você tem 7 dias [trocas.md]."
    assert fontes == ["trocas.md"]


def test_erro_de_rede_nao_vaza_a_chave(pasta, monkeypatch):  # 6
    def falha(*a, **k):
        raise urllib.error.URLError("sem rede")
    monkeypatch.setattr(ad.urllib.request, "urlopen", falha)
    with pytest.raises(RuntimeError) as e:
        ad.responder("prazo de entrega", pasta, chamar=ad.chamar_modelo,
                     base_url="http://h/v1", modelo="m", chave="SEGREDO123")
    assert "Não consegui falar com o modelo em http://h/v1" in str(e.value)
    assert "SEGREDO123" not in str(e.value)


def test_chamar_modelo_le_o_conteudo(monkeypatch):  # 6
    class Resp(io.BytesIO):
        def __enter__(self): return self
        def __exit__(self, *a): return False
    corpo = json.dumps({"choices": [{"message": {"content": "olá"}}]}).encode()
    monkeypatch.setattr(ad.urllib.request, "urlopen", lambda req, timeout=None: Resp(corpo))
    req = ad.montar_requisicao("http://h/v1", "m", [], None)
    assert ad.chamar_modelo(req, "http://h/v1") == "olá"


def test_linha_de_comando(pasta, capsys, monkeypatch):  # 7
    usados = {}
    def falso(req, base_url):
        usados["url"] = req.full_url
        usados["modelo"] = json.loads(req.data)["model"]
        usados["auth"] = req.get_header("Authorization")
        return "Sete dias [trocas.md]."
    monkeypatch.delenv("ASSISTENTE_BASE_URL", raising=False)
    monkeypatch.delenv("ASSISTENTE_MODELO", raising=False)
    monkeypatch.setenv("ASSISTENTE_API_KEY", "K1")
    assert ad.main(["Como devolver um produto?", "--docs", str(pasta)], chamar=falso) == 0
    saida = capsys.readouterr().out
    assert "Sete dias [trocas.md]." in saida
    assert "Fontes: trocas.md" in saida
    assert usados["url"] == "http://127.0.0.1:8080/v1/chat/completions"
    assert usados["modelo"] == "qwen4"
    assert usados["auth"] == "Bearer K1"
    assert "K1" not in saida


@pytest.mark.parametrize("resposta", [
    "Não encontrei isso nos documentos.",
    "**Não encontrei isso nos documentos.**",
    '"Não encontrei isso nos documentos"',
])
def test_modelo_diz_que_nao_achou_sem_fontes(pasta, resposta):  # 6
    _, fontes = ad.responder("prazo de validade", pasta, chamar=lambda req, base_url: resposta,
                             base_url="http://x/v1", modelo="m", chave=None)
    assert fontes == []


def test_resposta_parcial_mantem_fontes(pasta):  # 6
    _, fontes = ad.responder("prazo de entrega", pasta,
                             chamar=lambda req, base_url: "São 5 dias [entrega.txt]. Não encontrei isso nos documentos.",
                             base_url="http://x/v1", modelo="m", chave=None)
    assert "entrega.txt" in fontes
