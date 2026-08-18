import json
import os
import base64
from io import BytesIO

import mysql.connector
from PIL import Image, UnidentifiedImageError
from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, request, url_for
from openai import OpenAI

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "chave-local-de-desenvolvimento")
app.config["MAX_CONTENT_LENGTH"] = 9 * 1024 * 1024

IA_INDISPONIVEL = "Análise por IA indisponível. Configure a variável OPENAI_API_KEY."
TAMANHO_MAXIMO_IMAGEM = 8 * 1024 * 1024
FORMATOS_PERMITIDOS = {"JPEG": "image/jpeg", "PNG": "image/png", "WEBP": "image/webp"}

DIMENSOES_IA = {
    "clareza_informacional": "Clareza informacional",
    "adequacao_publico": "Adequação ao público",
    "comunicacao_visual": "Comunicação visual",
    "estrategia_comunicacional": "Estratégia comunicacional",
    "acessibilidade": "Acessibilidade",
}


def esquema_resposta_publicacao():
    """Define o contrato JSON exigido da IA para facilitar o uso no frontend."""
    campos_dimensao = {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "evidencias": {"type": "array", "items": {"type": "string"}},
            "interpretacao": {"type": "string"},
            "pontos_positivos": {"type": "array", "items": {"type": "string"}},
            "pontos_melhoria": {"type": "array", "items": {"type": "string"}},
            "recomendacao": {"type": "string"},
            "confianca": {"type": "string", "enum": ["baixo", "médio", "alto"]},
        },
        "required": ["evidencias", "interpretacao", "pontos_positivos", "pontos_melhoria", "recomendacao", "confianca"],
    }
    return {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            **{chave: campos_dimensao for chave in DIMENSOES_IA},
            "sintese": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "pontos_positivos": {"type": "array", "items": {"type": "string"}},
                    "pontos_atencao": {"type": "array", "items": {"type": "string"}},
                    "recomendacoes_prioritarias": {"type": "array", "items": {"type": "string"}, "minItems": 3, "maxItems": 3},
                    "limitacoes": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["pontos_positivos", "pontos_atencao", "recomendacoes_prioritarias", "limitacoes"],
            },
        },
        "required": [*DIMENSOES_IA, "sintese"],
    }


def preparar_imagem(arquivo):
    """Valida o conteúdo real da imagem e devolve uma data URL para a OpenAI."""
    conteudo = arquivo.read(TAMANHO_MAXIMO_IMAGEM + 1)
    if not conteudo:
        raise ValueError("Selecione uma imagem para realizar a análise.")
    if len(conteudo) > TAMANHO_MAXIMO_IMAGEM:
        raise ValueError("A imagem deve ter no máximo 8 MB.")
    try:
        imagem = Image.open(BytesIO(conteudo))
        formato = imagem.format
        imagem.verify()
    except (UnidentifiedImageError, OSError):
        raise ValueError("O arquivo enviado não é uma imagem válida.") from None
    if formato not in FORMATOS_PERMITIDOS:
        raise ValueError("Formato não permitido. Envie uma imagem JPG, PNG ou WEBP.")
    codificada = base64.b64encode(conteudo).decode("ascii")
    return f"data:{FORMATOS_PERMITIDOS[formato]};base64,{codificada}"


def numero(campo, padrao=0.0):
    """Converte um campo do formulário em número sem interromper a aplicação."""
    try:
        return max(float(request.form.get(campo, padrao) or padrao), 0)
    except ValueError:
        return padrao


def pontos_respostas(nomes, maximo):
    valores = {"sim": 1, "parcialmente": 0.5, "nao": 0}
    total = sum(valores.get(request.form.get(nome), 0) for nome in nomes)
    return round(total / len(nomes) * maximo, 1)


def calcular_notas(dados):
    perfil = 3  # nome e foto são informados/avaliados pelo próprio usuário
    perfil += 3 if dados["usuario_instagram"] else 0
    perfil += min(len(dados["bio"]) / 80, 1) * 5
    perfil += 2 if dados["possui_link"] else 0
    perfil += 2 if dados["possui_destaques"] else 0

    formatos = sum(valor > 0 for valor in (dados["reels"], dados["carrosseis"], dados["imagens"]))
    conteudo = formatos / 3 * 8
    analisados = max(dados["posts_analisados"], 1)
    conteudo += min(dados["reels"] / analisados, 0.3) / 0.3 * 5
    conteudo += min(dados["carrosseis"] / analisados, 0.3) / 0.3 * 4
    conteudo += min(dados["frequencia"] / 3, 1) * 3

    frequencia = min(dados["frequencia"] / 4, 1) * 10
    taxa = 0
    if dados["seguidores"]:
        taxa = (dados["curtidas"] + dados["comentarios"]) / dados["seguidores"] * 100
    engajamento = min(taxa / 5, 1) * 10

    return {
        "perfil": round(min(perfil, 15), 1),
        "identidade": pontos_respostas(["paleta", "tipografia", "identidade", "capas", "feed"], 20),
        "conteudo": round(min(conteudo, 20), 1),
        # A nota inicial de legendas usa evidências objetivas; a IA não cria pontos.
        "legendas": round(sum(bool(texto.strip()) for texto in dados["legendas"]) / 3 * 15, 1),
        "frequencia": round(frequencia, 1),
        "engajamento": round(engajamento, 1),
        "acessibilidade": pontos_respostas(["legivel", "contraste", "sem_excesso", "compreensivel"], 10),
        "taxa_engajamento": round(taxa, 2),
    }


def analisar_com_ia(dados, notas):
    if not os.getenv("OPENAI_API_KEY"):
        return None, IA_INDISPONIVEL

    prompt = f"""Você é um analista de conteúdo para Instagram. Responda somente em JSON válido.
Não altere nem invente notas. Os cálculos quantitativos já foram feitos em Python.
Perfil: {json.dumps(dados, ensure_ascii=False)}
Notas calculadas: {json.dumps(notas, ensure_ascii=False)}
Rubrica: perfil 15, identidade 20, conteúdo 20, legendas 15, frequência 10,
engajamento 10 e acessibilidade 10.
Retorne as chaves: avaliacao_bio (texto), avaliacao_legendas (texto),
pontos_fortes (lista), melhorias (lista), recomendacoes (lista), ideias_posts (5 itens),
ideias_reels (3 itens), ideias_stories (3 itens) e bio_sugerida (texto; vazio se desnecessária).
Use português brasileiro, orientações concretas e linguagem didática."""
    try:
        resposta = OpenAI().chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            temperature=0.4,
        )
        return json.loads(resposta.choices[0].message.content), None
    except Exception:
        return None, "A análise por IA não pôde ser concluída. Verifique a chave e tente novamente."


def analisar_publicacao_com_ia(imagem_data_url, legenda, publico_alvo):
    contexto_publico = publico_alvo or "Não informado. Explicite a limitação de contexto nessa dimensão."
    instrucao = f"""Analise criticamente esta publicação do Instagram para fins educacionais.
Legenda: {legenda}
Público-alvo: {contexto_publico}

Examine obrigatoriamente: clareza informacional; adequação ao público; comunicação visual;
estratégia comunicacional; e acessibilidade. Considere a imagem e a legenda simultaneamente.
Em cada dimensão, cite somente evidências observáveis, interprete com cautela, apresente aspectos
positivos, possíveis melhorias, uma recomendação e confiança. Não invente elementos visuais.
Não trate a avaliação como verdade absoluta nem atribua notas. Use formulações como “há indícios”
e “uma possível melhoria seria”. Em acessibilidade, registre o que não pode ser verificado.
Na síntese, forneça exatamente três recomendações prioritárias e explicite limitações culturais,
institucionais, contextuais, de público e da própria leitura automatizada."""
    resposta = OpenAI().chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        messages=[{
            "role": "user",
            "content": [
                {"type": "text", "text": instrucao},
                {"type": "image_url", "image_url": {"url": imagem_data_url, "detail": "high"}},
            ],
        }],
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "analise_critica_publicacao",
                "strict": True,
                "schema": esquema_resposta_publicacao(),
            },
        },
        temperature=0.2,
    )
    conteudo = resposta.choices[0].message.content
    if not conteudo:
        raise RuntimeError("A API não devolveu conteúdo para a análise.")
    return json.loads(conteudo)


def conectar_banco():
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"), port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER", "root"), password=os.getenv("MYSQL_PASSWORD", ""),
        database=os.getenv("MYSQL_DATABASE", "socialdash"),
    )


def salvar_analise(dados, notas, resultado_ia, classificacao):
    conexao = conectar_banco()
    cursor = conexao.cursor()
    campos_lista = lambda chave: "\n".join(resultado_ia.get(chave, [])) if resultado_ia else ""
    comando = """INSERT INTO analises
        (nome_perfil, usuario_instagram, segmento, seguidores, total_posts, bio,
         nota_perfil, nota_identidade, nota_conteudo, nota_legendas, nota_frequencia,
         nota_engajamento, nota_acessibilidade, nota_geral, classificacao,
         pontos_fortes, melhorias, recomendacoes, resposta_ia)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""
    valores = (dados["nome_perfil"], dados["usuario_instagram"], dados["segmento"],
        dados["seguidores"], dados["total_posts"], dados["bio"], notas["perfil"],
        notas["identidade"], notas["conteudo"], notas["legendas"], notas["frequencia"],
        notas["engajamento"], notas["acessibilidade"], notas["geral"], classificacao,
        campos_lista("pontos_fortes"), campos_lista("melhorias"), campos_lista("recomendacoes"),
        json.dumps(resultado_ia or {}, ensure_ascii=False))
    cursor.execute(comando, valores)
    conexao.commit()
    analise_id = cursor.lastrowid
    cursor.close()
    conexao.close()
    return analise_id


def classificar(nota):
    if nota >= 90: return "Excelente"
    if nota >= 80: return "Muito Bom"
    if nota >= 70: return "Bom"
    if nota >= 60: return "Regular"
    return "Necessita Melhorias"


@app.route("/")
def inicio():
    return render_template("index.html")


@app.route("/analise-ia")
def pagina_analise_ia():
    return render_template("analise_ia.html")


@app.route("/api/analisar-publicacao", methods=["POST"])
def api_analisar_publicacao():
    if not os.getenv("OPENAI_API_KEY"):
        return {"erro": IA_INDISPONIVEL}, 503

    arquivo = request.files.get("imagem")
    legenda = request.form.get("legenda", "").strip()
    publico_alvo = request.form.get("publico_alvo", "").strip()
    if not arquivo:
        return {"erro": "Selecione uma imagem para realizar a análise."}, 400
    if not legenda:
        return {"erro": "Informe a legenda da publicação."}, 400
    if len(legenda) > 5000 or len(publico_alvo) > 1000:
        return {"erro": "A legenda ou o público-alvo ultrapassa o tamanho permitido."}, 400

    try:
        imagem_data_url = preparar_imagem(arquivo)
        analise = analisar_publicacao_com_ia(imagem_data_url, legenda, publico_alvo)
        return analise
    except ValueError as erro:
        return {"erro": str(erro)}, 400
    except (json.JSONDecodeError, RuntimeError):
        return {"erro": "A IA retornou uma resposta incompleta. Tente novamente."}, 502
    except Exception:
        app.logger.exception("Falha ao analisar publicação com a OpenAI")
        return {"erro": "Não foi possível conectar à IA agora. Verifique a configuração e tente novamente."}, 502


@app.errorhandler(413)
def arquivo_grande(_erro):
    return {"erro": "O envio ultrapassou o limite permitido. Use uma imagem de até 8 MB."}, 413


@app.route("/avaliacao", methods=["GET", "POST"])
def avaliacao():
    if request.method == "GET":
        return render_template("avaliacao.html")
    dados = {
        "nome_perfil": request.form.get("nome_perfil", "").strip(),
        "usuario_instagram": request.form.get("usuario_instagram", "").strip().lstrip("@"),
        "segmento": request.form.get("segmento", "").strip(), "seguidores": int(numero("seguidores")),
        "total_posts": int(numero("total_posts")), "bio": request.form.get("bio", "").strip(),
        "possui_link": request.form.get("possui_link") == "sim",
        "possui_destaques": request.form.get("possui_destaques") == "sim",
        "posts_analisados": int(numero("posts_analisados")), "reels": int(numero("reels")),
        "carrosseis": int(numero("carrosseis")), "imagens": int(numero("imagens")),
        "frequencia": numero("frequencia"), "curtidas": numero("curtidas"),
        "comentarios": numero("comentarios"), "compartilhamentos": numero("compartilhamentos"),
        "salvamentos": numero("salvamentos"),
        "legendas": [request.form.get(f"legenda_{n}", "") for n in range(1, 4)],
    }
    notas = calcular_notas(dados)
    notas["geral"] = round(sum(notas[chave] for chave in ("perfil", "identidade", "conteudo", "legendas", "frequencia", "engajamento", "acessibilidade")), 1)
    classificacao = classificar(notas["geral"])
    resultado_ia, aviso_ia = analisar_com_ia(dados, notas)
    analise_id = None
    try:
        analise_id = salvar_analise(dados, notas, resultado_ia, classificacao)
    except mysql.connector.Error:
        flash("Não foi possível salvar no MySQL. Confira a configuração do banco.", "aviso")
    return render_template("resultado.html", dados=dados, notas=notas, classificacao=classificacao,
                           ia=resultado_ia, aviso_ia=aviso_ia, analise_id=analise_id)


@app.route("/historico")
def historico():
    try:
        conexao = conectar_banco()
        cursor = conexao.cursor(dictionary=True)
        cursor.execute("SELECT id, nome_perfil, usuario_instagram, nota_geral, classificacao, data_analise FROM analises ORDER BY data_analise DESC")
        analises = cursor.fetchall()
        cursor.close(); conexao.close()
        return render_template("historico.html", analises=analises)
    except mysql.connector.Error:
        flash("Histórico indisponível. Configure e importe o banco MySQL.", "aviso")
        return render_template("historico.html", analises=[])


@app.route("/resultado/<int:analise_id>")
def resultado_salvo(analise_id):
    try:
        conexao = conectar_banco(); cursor = conexao.cursor(dictionary=True)
        cursor.execute("SELECT * FROM analises WHERE id = %s", (analise_id,)); registro = cursor.fetchone()
        cursor.close(); conexao.close()
    except mysql.connector.Error:
        registro = None
    if not registro:
        flash("Análise não encontrada.", "aviso")
        return redirect(url_for("historico"))
    notas = {chave: float(registro[f"nota_{chave}"]) for chave in ("perfil", "identidade", "conteudo", "legendas", "frequencia", "engajamento", "acessibilidade")}
    notas["geral"] = float(registro["nota_geral"])
    dados = {"nome_perfil": registro["nome_perfil"], "usuario_instagram": registro["usuario_instagram"], "segmento": registro["segmento"]}
    return render_template("resultado.html", dados=dados, notas=notas, classificacao=registro["classificacao"],
        ia=json.loads(registro["resposta_ia"] or "{}"), aviso_ia=None, analise_id=analise_id)


if __name__ == "__main__":
    app.run(debug=True)
