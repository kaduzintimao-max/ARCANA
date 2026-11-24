
import os
import io
import asyncio
import unicodedata
import aiohttp
from dotenv import load_dotenv
from collections.abc import Mapping
from typing import Any

import discord
from discord import app_commands
from discord.ext import commands

from cartas import sortear_cartas, retornar_todas_as_cartas, verificar_banco
import re
import traceback
import hashlib
from datetime import datetime
from zoneinfo import ZoneInfo

BASE_IMAGENS = "https://raw.githubusercontent.com/seven102161/elaine-tarot-cards/main/cards/"

def normalizar_nome(nome):
    nome = nome.lower().strip()
    nome = nome.replace(" ", "-")
    nome = nome.replace("á", "a").replace("ã", "a")
    nome = nome.replace("é", "e").replace("ê", "e")
    nome = nome.replace("í", "i").replace("ó", "o")
    nome = nome.replace("ô", "o").replace("ú", "u")
    nome = nome.replace("ç", "c")
    nome = re.sub(r"[^a-z0-9-]", "", nome)
    return nome

def imagem_carta(nome):
    nome_formatado = normalizar_nome(nome)
    return f"{BASE_IMAGENS}{nome_formatado}.jpg"
def interpretar_tiragem(pergunta, cartas_sorteadas):
    pergunta = pergunta.strip()

    nomes = []
    significados = []

    for carta in cartas_sorteadas:
        nome = carta.get("nome", carta.get("name", "Carta"))
        significado = carta.get(
            "significado",
            carta.get("meaning", "Sem significado disponível.")
        )
        orientacao = carta.get(
            "orientacao",
            carta.get("orientation", "normal")
        )

        nomes.append(nome)
        significados.append(
            f"{nome} ({orientacao}): {significado}"
        )

    if len(nomes) == 1:
        conexao = (
            f"A carta {nomes[0]} simboliza o tema central "
            "da sua pergunta. Considere o significado dela como "
            "um ponto de reflexão sobre sua situação."
        )

    elif len(nomes) == 3:
        conexao = (
            f"A primeira carta ({nomes[0]}) representa o ponto "
            f"de partida. A segunda ({nomes[1]}) acrescenta "
            f"uma perspectiva ou desafio. A terceira ({nomes[2]}) "
            "indica uma direção possível ou conselho. "
            "Observe como os três significados se complementam."
        )

    else:
        conexao = (
            "Observe a sequência das cartas como uma narrativa: "
            "o que inicia a situação, o que influencia seu "
            "desenvolvimento, quais desafios aparecem e que "
            "possibilidades podem ser consideradas. "
            "Procure temas que se repetem ou se contrastam."
        )

    resultado = (
        f"🔮 Pergunta: {pergunta}\n\n"
        "🃏 Cartas sorteadas:\n"
        + "\n".join(significados)
        + "\n\n✨ Interpretação conjunta:\n"
        + conexao
        + "\n\n🌙 Conselho: use esta leitura como reflexão "
        "simbólica, não como uma previsão garantida."
    )

    return resultado


# ============================================================
# CONFIGURAÇÕES
# ============================================================

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
GUILD_ID = 1573952675240874136

GUILD = discord.Object(id=GUILD_ID)

COR_PRINCIPAL = discord.Color.from_rgb(91, 55, 145)
COR_SECUNDARIA = discord.Color.from_rgb(201, 165, 91)
COR_NOTURNA = discord.Color.from_rgb(35, 28, 57)
COR_ERRO = discord.Color.from_rgb(190, 65, 85)


# ============================================================
# FUNÇÕES AUXILIARES
# ============================================================

def normalizar_chave(texto: str) -> str:
    """Remove acentos e padroniza nomes de campos."""
    texto = unicodedata.normalize("NFKD", str(texto))
    texto = "".join(
        caractere
        for caractere in texto
        if not unicodedata.combining(caractere)
    )
    return texto.lower().replace("_", "").replace(" ", "")


def obter_campo(objeto: Any, nomes: tuple[str, ...], padrao=None):
    """Procura um campo em dicionários ou objetos."""
    if isinstance(objeto, Mapping):
        campos = {
            normalizar_chave(chave): valor
            for chave, valor in objeto.items()
        }

        for nome in nomes:
            chave = normalizar_chave(nome)
            if chave in campos:
                return campos[chave]

    for nome in nomes:
        if hasattr(objeto, nome):
            return getattr(objeto, nome)

    return padrao


def converter_texto(valor: Any, padrao: str = "") -> str:
    if valor is None:
        return padrao

    if isinstance(valor, Mapping):
        return ", ".join(
            f"{chave}: {conteudo}"
            for chave, conteudo in valor.items()
        )

    return str(valor)


def preparar_lista_cartas(resultado: Any) -> list:
    """Aceita diferentes formatos comuns de retorno."""

    if resultado is None:
        return []

    # Alguns módulos retornam (lista_de_cartas, informações_extras).
    if (
        isinstance(resultado, tuple)
        and len(resultado) == 2
        and isinstance(resultado[0], (list, tuple))
    ):
        resultado = resultado[0]

    # Alguns módulos colocam as cartas dentro de uma chave.
    if isinstance(resultado, Mapping):
        cartas_internas = obter_campo(
            resultado,
            ("cartas", "tiragem", "resultado", "cards"),
        )

        if cartas_internas is not None:
            resultado = cartas_internas
        else:
            return [resultado]

    if isinstance(resultado, (list, tuple)):
        return list(resultado)

    return [resultado]


def interpretar_orientacao(valor: Any) -> str:
    if valor is None:
        return "Não informada"

    if isinstance(valor, bool):
        return "Invertida" if valor else "Normal"

    texto = converter_texto(valor).strip()

    if not texto:
        return "Não informada"

    return texto.capitalize()


def normalizar_carta(item: Any) -> dict:
    """Transforma diferentes estruturas em um formato único."""

    orientacao_extra = None

    # Suporte a tuplas com campos posicionais.
    if isinstance(item, tuple):
        if len(item) >= 3 and isinstance(item[0], str):
            dados = {
                "nome": item[0],
                "naipe": item[1],
                "significado": item[2],
            }

            if len(item) >= 4:
                dados["orientacao"] = item[3]

            item = dados

        elif len(item) == 2:
            item, orientacao_extra = item

    # Alguns retornos usam uma chave "carta" para guardar os dados.
    carta_interna = obter_campo(
        item,
        ("carta", "card"),
    )

    if carta_interna is not None and not isinstance(item, str):
        dados_internos = carta_interna

        if isinstance(dados_internos, (str, int)):
            nome_interno = dados_internos
        else:
            nome_interno = obter_campo(
                dados_internos,
                ("nome", "name", "titulo", "title"),
            )

        if nome_interno is not None:
            item_principal = dados_internos
        else:
            item_principal = item
    else:
        item_principal = item

    nome = obter_campo(
        item_principal,
        ("nome", "name", "titulo", "title", "arcano"),
    )

    naipe = obter_campo(
        item_principal,
        ("naipe", "suit", "familia", "family"),
    )

    significado = obter_campo(
        item_principal,
        (
            "significado", "meaning", "interpretacao", "descricao",
            "description", "mensagem", "texto",
        ),
    )
    significado_normal = obter_campo(
        item_principal, ("normal", "upright", "em_pe", "significado_normal")
    )
    significado_invertido = obter_campo(
        item_principal, ("invertida", "reversed", "reversa", "significado_invertido")
    )

    orientacao = obter_campo(
        item,
        (
            "orientacao",
            "orientation",
            "posicao",
            "invertida",
            "reversa",
            "reversed",
        ),
    )

    if orientacao is None:
        orientacao = obter_campo(
            item_principal,
            (
                "orientacao",
                "orientation",
                "posicao",
                "invertida",
                "reversa",
                "reversed",
            ),
        )

    if orientacao is None:
        orientacao = orientacao_extra

    orientacao_texto = interpretar_orientacao(orientacao).lower()
    esta_invertida = "invert" in orientacao_texto or "revers" in orientacao_texto
    if significado is None:
        significado = significado_invertido if esta_invertida else significado_normal
        if significado is None:
            significado = significado_normal or significado_invertido

    # Significados podem estar separados entre normal e invertido.
    if isinstance(significado, Mapping):
        orientacao_texto = interpretar_orientacao(orientacao).lower()

        if "invert" in orientacao_texto or "revers" in orientacao_texto:
            significado = (
                significado.get("invertida")
                or significado.get("reversa")
                or significado.get("reversed")
                or significado.get("normal")
            )
        else:
            significado = (
                significado.get("normal")
                or significado.get("em_pe")
                or significado.get("upright")
                or significado.get("invertida")
            )

    if nome is None and isinstance(item_principal, str):
        nome = item_principal

    return {
        "nome": converter_texto(nome, "Carta sem nome"),
        "naipe": converter_texto(naipe),
        "significado": converter_texto(
            significado,
            "Significado não informado pelo cartas.py.",
        ),
        "orientacao": interpretar_orientacao(orientacao),
        "keywords": obter_campo(item_principal, ("keywords", "palavras_chave", "palavras-chave"), []),
        "imagem": obter_campo(item_principal, ("imagem", "image", "img"), ""),
        "numero": obter_campo(item_principal, ("numero", "number", "valor"), 0),
    }




def codigo_imagem_carta(carta: dict) -> str:
    """Converte os dados locais da carta no código exato do repositório de imagens."""
    naipe = normalizar_chave(carta.get("naipe", ""))
    try:
        numero = int(carta.get("numero", -1))
    except (TypeError, ValueError):
        return ""

    if naipe in ("arcanomaior", "arcanosmaiores") and 0 <= numero <= 21:
        return f"ar{numero:02d}"

    prefixos = {
        "paus": "wa",
        "copas": "cu",
        "espadas": "sw",
        "ouros": "pe",
    }
    sufixos = {
        1: "ac", 2: "02", 3: "03", 4: "04", 5: "05",
        6: "06", 7: "07", 8: "08", 9: "09", 10: "10",
        11: "pa", 12: "kn", 13: "qu", 14: "ki",
    }
    prefixo = prefixos.get(naipe)
    sufixo = sufixos.get(numero)
    return f"{prefixo}{sufixo}" if prefixo and sufixo else ""


def validar_catalogo_imagens() -> None:
    """Confere se as 78 cartas locais possuem códigos de imagem únicos e válidos."""
    verificar_banco()
    cartas_base = retornar_todas_as_cartas()
    codigos = [codigo_imagem_carta(carta) for carta in cartas_base]

    if len(cartas_base) != 78:
        raise ValueError(f"Esperadas 78 cartas; encontradas {len(cartas_base)}.")
    if any(not codigo for codigo in codigos):
        raise ValueError("Há carta sem código de imagem válido.")
    if len(set(codigos)) != 78:
        raise ValueError("Há códigos de imagem duplicados no catálogo.")


async def baixar_imagens_discord(codigos: list[str]) -> dict:
    """Baixa várias imagens numa sessão HTTP reutilizada e limita conexões simultâneas."""
    timeout = aiohttp.ClientTimeout(total=25, connect=10)
    limite = asyncio.Semaphore(4)
    imagens = {}

    async with aiohttp.ClientSession(timeout=timeout) as sessao:
        async def baixar(codigo: str):
            url = f"{BASE_IMAGENS}{codigo}.jpg"
            nome_arquivo = f"arcana_{codigo}.jpg"
            async with limite:
                try:
                    async with sessao.get(url) as resposta:
                        if resposta.status != 200:
                            print(f"[IMAGEM] HTTP {resposta.status}: {url}")
                            return codigo, None
                        dados = await resposta.read()
                        if not dados.startswith(b"\xff\xd8"):
                            print(f"[IMAGEM] Resposta não é JPEG válido: {url}")
                            return codigo, None
                        return codigo, discord.File(
                            io.BytesIO(dados), filename=nome_arquivo
                        )
                except Exception as erro:
                    print(
                        f"[IMAGEM] Falha ao baixar {codigo}: "
                        f"{type(erro).__name__}: {erro}"
                    )
                    return codigo, None

        resultados = await asyncio.gather(*(baixar(codigo) for codigo in codigos))
        imagens.update(resultados)

    return imagens


def gerar_interpretacao_contextual(pergunta: str, cartas: list, posicoes: list):
    """
    Faz uma leitura integrada: pergunta + significados efetivos das cartas +
    posição na tiragem + orientação. A síntese usa os temas presentes nos
    próprios textos da biblioteca, sem inventar acontecimentos ou certezas.
    """
    pergunta_limpa = " ".join(str(pergunta).split()).strip()
    temas = {
        "sentimentos e vínculos": ("amor", "sentimento", "relacao", "relacion", "uniao", "afeto", "emoc", "carinho", "amizad", "casal", "namor", "copas", "reciprocidade"),
        "comunicação e verdade": ("comunic", "conversa", "dialog", "verdade", "clareza", "express", "mensagem", "espada", "honest"),
        "ação e iniciativa": ("acao", "iniciativa", "coragem", "movimento", "atitude", "criativ", "paus", "energia", "determina"),
        "equilíbrio e escolhas": ("equilibr", "limite", "moder", "justic", "escolha", "decis", "harmonia", "temperanca"),
        "mudança e transformação": ("mudanca", "transform", "fim", "recomeco", "renov", "transic", "morte", "torre", "roda"),
        "segurança e estabilidade": ("segur", "estabil", "estrutura", "planej", "respons", "constan", "confianca", "ouros", "material"),
        "crescimento e aprendizado": ("crescimento", "aprend", "estudo", "dedic", "desenvolv", "experien", "aperfeico"),
        "emoções e intuição": ("intuic", "sensibil", "sonho", "subconsciente", "esperanca", "medo", "lua", "estrela", "sacerdotisa"),
        "conflito e bloqueios": ("conflit", "desafio", "tensao", "obstac", "resist", "compet", "defesa", "bloqueio", "preocup"),
        "autonomia e realização": ("independ", "autonomia", "reconhec", "sucesso", "realiz", "prosper", "conquista", "mundo", "sol"),
        "pausa e reflexão": ("pausa", "espera", "reflex", "isolamento", "recuo", "suspens", "enforcado", "eremita"),
    }

    def normalizar(texto):
        return normalizar_chave(str(texto or ""))

    def invertida(carta):
        orientacao = normalizar(carta.get("orientacao", ""))
        return "invert" in orientacao or "revers" in orientacao

    def texto_carta(carta):
        return " ".join(str(carta.get("significado", "")).split()).strip()

    def temas_da(carta):
        base = normalizar(" ".join([
            texto_carta(carta),
            " ".join(str(x) for x in (carta.get("keywords") or []))
            if not isinstance(carta.get("keywords"), str)
            else carta.get("keywords"),
            str(carta.get("naipe", "")),
        ]))
        return {tema for tema, termos in temas.items() if any(t in base for t in termos)}

    def resumir(texto, limite=560):
        texto = " ".join(str(texto or "").split()).strip()
        if len(texto) <= limite:
            return texto or "A biblioteca não possui significado cadastrado para esta carta."
        corte = texto[:limite].rsplit(" ", 1)[0]
        return corte + "..."

    total = len(cartas)
    leituras = []
    conjuntos_temas = []
    for indice, carta in enumerate(cartas):
        nome = carta.get("nome", "Carta")
        posicao = posicoes[indice] if indice < len(posicoes) else f"Posição {indice + 1}"
        significado = texto_carta(carta)
        temas_carta = temas_da(carta)
        conjuntos_temas.append(temas_carta)
        palavras = carta.get("keywords") or []
        if isinstance(palavras, str):
            palavras = [p.strip() for p in palavras.split(",") if p.strip()]
        palavras_texto = ", ".join(str(p) for p in palavras[:5])
        orientacao = "invertida" if invertida(carta) else "normal"

        if invertida(carta):
            leitura_orientacao = (
                "A carta saiu invertida; por isso, seu significado invertido já "
                "está incorporado à leitura e pode apontar bloqueio, excesso, "
                "atraso ou necessidade de rever esse tema."
            )
        else:
            leitura_orientacao = (
                "A carta saiu na posição normal; seu significado é considerado "
                "em expressão mais direta, como recurso, movimento ou possibilidade."
            )

        if indice == 0:
            relacao = "Ela abre a leitura e estabelece o primeiro elemento da situação."
        else:
            comuns = conjuntos_temas[indice - 1] & temas_carta
            if comuns:
                relacao = (
                    f"Em conjunto com {cartas[indice - 1].get('nome', 'a carta anterior')}, "
                    f"reforça o tema de {', '.join(sorted(comuns))}."
                )
            else:
                relacao = (
                    f"Em conjunto com {cartas[indice - 1].get('nome', 'a carta anterior')}, "
                    "acrescenta uma camada diferente à história da tiragem; "
                    "a leitura deve considerar os dois significados ao mesmo tempo."
                )

        detalhe_palavras = (
            f" Palavras-chave associadas: {palavras_texto}."
            if palavras_texto else ""
        )
        leituras.append(
            f"**{posicao} — {nome}**\n"
            f"**Significado considerado:** {resumir(significado)}\n\n"
            f"**Papel na pergunta:** Dentro da questão “{pergunta_limpa}”, "
            f"esta carta ocupa a posição de {posicao.lower()}. "
            f"{leitura_orientacao} {relacao}{detalhe_palavras}"
        )

    contagem = {}
    for conjunto in conjuntos_temas:
        for tema in conjunto:
            contagem[tema] = contagem.get(tema, 0) + 1
    temas_repetidos = sorted(
        (tema for tema, quantidade in contagem.items() if quantidade >= 2),
        key=lambda tema: contagem[tema],
        reverse=True,
    )
    temas_gerais = sorted(
        contagem,
        key=lambda tema: contagem[tema],
        reverse=True,
    )
    nomes = ", ".join(carta.get("nome", "Carta") for carta in cartas)
    significados_combinados = " ".join(texto_carta(carta) for carta in cartas)
    resumo_combinado = resumir(significados_combinados, 1150)

    if total == 1:
        sintese = (
            f"Para a pergunta **{pergunta_limpa}**, **{nomes}** concentra a resposta "
            f"simbólica da tiragem. {resumo_combinado} "
            "Assim, a carta orienta a observar como esse significado aparece "
            "na situação concreta que motivou sua pergunta."
        )
    else:
        if temas_repetidos:
            eixo = ", ".join(temas_repetidos[:3])
            conexao = (
                f"Os significados se encontram principalmente em **{eixo}**. "
                "Como esses assuntos aparecem em mais de uma carta, funcionam "
                "como o fio condutor da resposta."
            )
        elif temas_gerais:
            eixo = ", ".join(temas_gerais[:4])
            conexao = (
                f"A combinação reúne **{eixo}**. Em vez de indicar uma única "
                "mensagem isolada, as cartas mostram aspectos diferentes que "
                "precisam ser lidos em sequência."
            )
        else:
            conexao = (
                "Os textos da biblioteca não apresentam palavras-chave suficientes "
                "para apontar um tema repetido; por isso, a síntese respeita os "
                "significados individuais e a ordem das posições."
            )

        primeira = cartas[0].get("nome", "A primeira carta")
        ultima = cartas[-1].get("nome", "A última carta")
        if total == 3:
            percurso = (
                f"**{primeira}** apresenta a situação; a carta central mostra "
                "o que interfere nela ou precisa ser considerado; e "
                f"**{ultima}** encerra com a direção/conselho da tiragem."
            )
        else:
            percurso = (
                f"A sequência começa com **{primeira}**, desenvolve o contexto "
                "e os obstáculos nas posições intermediárias e termina com "
                f"**{ultima}**, que oferece o conselho final."
            )

        sintese = (
            f"**Leitura conjunta da pergunta: “{pergunta_limpa}”**\n"
            f"As cartas **{nomes}** não devem ser interpretadas como respostas "
            f"separadas. {conexao} {percurso}\n\n"
            f"**O que a combinação acrescenta:** {resumo_combinado}"
        )

    conselho_carta = texto_carta(cartas[-1]) if cartas else ""
    conselho = (
        f"**Conselho final:** retome o significado de "
        f"**{cartas[-1].get('nome', 'última carta') if cartas else 'última carta'}** "
        f"na posição final: {resumir(conselho_carta, 420)} "
        "Use essa orientação como reflexão e compare-a com os fatos, "
        "sem tratar a tiragem como certeza sobre decisões ou sentimentos de terceiros."
    )
    return leituras, sintese, conselho

def criar_embed_erro(mensagem: str) -> discord.Embed:
    embed = discord.Embed(
        title="Algo deu errado",
        description=mensagem,
        color=COR_ERRO,
    )
    embed.set_footer(text="ARCANA • Oráculo")
    return embed


# ============================================================
# BOT
# ============================================================

class ArcanaBot(commands.Bot):

    def __init__(self):
        intents = discord.Intents.default()

        super().__init__(
            command_prefix="!",
            intents=intents,
        )

    async def setup_hook(self):
        """Valida a base e registra os comandos no servidor configurado."""

        try:
            validar_catalogo_imagens()
            print("[ARCANA] Banco validado: 78 cartas e 78 códigos de imagem únicos.")
            # Registra as cinco variantes persistentes para que os menus da
            # biblioteca continuem funcionando mesmo após reiniciar o bot.
            for categoria in CATEGORIAS_BIBLIOTECA:
                self.add_view(BibliotecaView(categoria))
            comandos = await self.tree.sync(guild=GUILD)

            print(
                f"ARCANA conectado à árvore de comandos. "
                f"{len(comandos)} comando(s) sincronizado(s) "
                f"no servidor {GUILD_ID}."
            )

        except discord.HTTPException as erro:
            print(f"Erro ao sincronizar os comandos: {erro}")
            raise

    async def on_ready(self):
        print("----------------------------------")
        print(f"ARCANA conectado como: {self.user}")
        print(f"ID do bot: {self.user.id}")
        print(f"Servidor configurado: {GUILD_ID}")
        print("----------------------------------")


bot = ArcanaBot()


# ============================================================
# BIBLIOTECA INTERATIVA
# ============================================================

CATEGORIAS_BIBLIOTECA = {
    "maiores": ("Arcanos Maiores", "Arcano Maior", "🌟"),
    "copas": ("Copas", "Copas", "❤️"),
    "ouros": ("Ouros", "Ouros", "🪙"),
    "espadas": ("Espadas", "Espadas", "⚔️"),
    "paus": ("Paus", "Paus", "🍀"),
}


def cartas_da_categoria(chave: str) -> list[dict]:
    """Obtém cartas diretamente do catálogo original, sem duplicar dados."""
    if chave not in CATEGORIAS_BIBLIOTECA:
        chave = "maiores"
    naipe = CATEGORIAS_BIBLIOTECA[chave][1]
    return [
        carta for carta in retornar_todas_as_cartas()
        if normalizar_chave(carta.get("naipe", "")) == normalizar_chave(naipe)
    ]


def embed_categoria_biblioteca(chave: str) -> discord.Embed:
    titulo, _, simbolo = CATEGORIAS_BIBLIOTECA[chave]
    cartas = cartas_da_categoria(chave)
    nomes = "\n".join(
        f"`{indice + 1:02d}`  {carta.get('nome', 'Carta sem nome')}"
        for indice, carta in enumerate(cartas)
    )
    embed = discord.Embed(
        title=f"✦ ARCANA • Biblioteca • {titulo} {simbolo}",
        description=(
            "Explore os arcanos e selecione uma carta no menu abaixo.\n\n"
            f"{nomes}"
        ),
        color=COR_NOTURNA,
    )
    embed.set_footer(
        text=f"{len(cartas)} cartas nesta categoria • Selecione uma carta para abrir seus detalhes"
    )
    return embed


def embed_detalhe_biblioteca(carta: dict) -> discord.Embed:
    nome = str(carta.get("nome", "Carta sem nome"))
    naipe = str(carta.get("naipe", ""))
    normal = str(carta.get("normal", "Significado não cadastrado."))
    invertida = str(carta.get("invertida", "Interpretação invertida não cadastrada."))
    palavras = carta.get("keywords") or []
    if isinstance(palavras, str):
        palavras = [item.strip() for item in palavras.split(",") if item.strip()]
    simbolismo = ", ".join(str(item) for item in palavras) or "Os símbolos desta carta convidam à contemplação."

    embed = discord.Embed(
        title=f"✧ {nome} ✧",
        description=(
            f"**{naipe}**\n\n"
            "Uma carta do universo ARCANA. Explore seus significados e observe "
            "como seus símbolos podem dialogar com diferentes momentos."
        ),
        color=COR_PRINCIPAL,
    )
    embed.add_field(name="☾ Significado geral", value=normal[:1024], inline=False)
    embed.add_field(name="✦ Simbolismo", value=simbolismo[:1024], inline=False)
    embed.add_field(name="↑ Interpretação normal", value=normal[:1024], inline=False)
    embed.add_field(name="↓ Interpretação invertida", value=invertida[:1024], inline=False)
    embed.set_footer(text="ARCANA • Biblioteca dos 78 arcanos")
    return embed


class BibliotecaCategoriaSelect(discord.ui.Select):
    def __init__(self, categoria_atual: str):
        opcoes = [
            discord.SelectOption(
                label=nome,
                value=chave,
                description=("22 cartas" if chave == "maiores" else "14 cartas"),
                emoji=simbolo,
                default=(chave == categoria_atual),
            )
            for chave, (nome, _, simbolo) in CATEGORIAS_BIBLIOTECA.items()
        ]
        super().__init__(
            placeholder="Escolha uma categoria de arcanos...",
            min_values=1,
            max_values=1,
            options=opcoes,
            row=0,
            custom_id=f"arcana:biblioteca:categoria:{categoria_atual}",
        )

    async def callback(self, interaction: discord.Interaction):
        categoria = self.values[0]
        await interaction.response.edit_message(
            embed=embed_categoria_biblioteca(categoria),
            view=BibliotecaView(categoria),
            attachments=[],
        )


class BibliotecaCartaSelect(discord.ui.Select):
    def __init__(self, categoria: str):
        cartas = cartas_da_categoria(categoria)
        opcoes = [
            discord.SelectOption(
                label=str(carta.get("nome", "Carta sem nome"))[:100],
                value=str(indice),
                description=str(carta.get("naipe", ""))[:100],
            )
            for indice, carta in enumerate(cartas)
        ]
        super().__init__(
            placeholder="Selecione uma carta para visualizar...",
            min_values=1,
            max_values=1,
            options=opcoes,
            row=1,
            custom_id=f"arcana:biblioteca:carta:{categoria}",
        )
        self.categoria = categoria

    async def callback(self, interaction: discord.Interaction):
        # Reconhece a interação imediatamente; o download da imagem pode demorar.
        await interaction.response.defer()
        cartas = cartas_da_categoria(self.categoria)
        carta = cartas[int(self.values[0])]
        embed = embed_detalhe_biblioteca(carta)
        codigo = codigo_imagem_carta(carta)
        arquivos = await baixar_imagens_discord([codigo]) if codigo else {}
        arquivo = arquivos.get(codigo) if codigo else None

        if arquivo is not None:
            embed.set_image(url=f"attachment://{arquivo.filename}")
            await interaction.edit_original_response(
                embed=embed,
                view=BibliotecaView(self.categoria),
                attachments=[arquivo],
            )
        else:
            if codigo:
                embed.set_image(url=f"{BASE_IMAGENS}{codigo}.jpg")
            await interaction.edit_original_response(
                embed=embed,
                view=BibliotecaView(self.categoria),
                attachments=[],
            )


class BibliotecaInicioButton(discord.ui.Button):
    def __init__(self, categoria: str):
        super().__init__(
            label="Ver categorias",
            emoji="🌙",
            style=discord.ButtonStyle.secondary,
            row=2,
            custom_id=f"arcana:biblioteca:inicio:{categoria}",
        )

    async def callback(self, interaction: discord.Interaction):
        await interaction.response.edit_message(
            embed=discord.Embed(
                title="✦ ARCANA • Biblioteca dos 78 Arcanos ✦",
                description=(
                    "Escolha uma categoria no menu superior e depois selecione "
                    "uma carta para conhecer seus significados, simbolismo e imagem.\n\n"
                    "**22 Arcanos Maiores**\n"
                    "**56 Arcanos Menores** • Copas, Ouros, Espadas e Paus"
                ),
                color=COR_NOTURNA,
            ),
            view=BibliotecaView(),
            attachments=[],
        )


class BibliotecaView(discord.ui.View):
    """Interface pública com controles renovados a cada interação."""

    def __init__(self, categoria: str | None = None):
        chave = categoria or "maiores"
        super().__init__(timeout=None)
        self.add_item(BibliotecaCategoriaSelect(chave))
        self.add_item(BibliotecaCartaSelect(chave))
        self.add_item(BibliotecaInicioButton(chave))


# ============================================================
# COMANDO /PING
# ============================================================

@bot.tree.command(
    name="ping",
    description="Verifica se o ARCANA está funcionando.",
    guild=GUILD,
)
async def ping(interaction: discord.Interaction):

    latencia = round(bot.latency * 1000)

    embed = discord.Embed(
        title="ARCANA • Pong!",
        description="O oráculo está online e funcionando.",
        color=COR_PRINCIPAL,
    )

    embed.add_field(
        name="Latência",
        value=f"`{latencia} ms`",
        inline=True,
    )

    embed.set_footer(text="ARCANA • Sistema ativo")

    await interaction.response.send_message(embed=embed)


# ============================================================
# COMANDO /AJUDA
# ============================================================

@bot.tree.command(
    name="ajuda",
    description="Mostra os comandos disponíveis.",
    guild=GUILD,
)
async def ajuda(interaction: discord.Interaction):

    embed = discord.Embed(
        title="ARCANA • Central de ajuda",
        description=(
            "Conheça os comandos disponíveis para consultar "
            "o oráculo e conhecer o ARCANA."
        ),
        color=COR_PRINCIPAL,
    )

    embed.add_field(
        name="/ping",
        value="Verifica se o bot está online e mostra a latência.",
        inline=False,
    )

    embed.add_field(
        name="/ajuda",
        value="Exibe esta lista de comandos.",
        inline=False,
    )

    embed.add_field(
        name="/sobre",
        value="Apresenta o projeto ARCANA.",
        inline=False,
    )

    embed.add_field(
        name="/biblioteca",
        value="Explore os 78 arcanos por categoria e abra cada carta com imagem e interpretações.",
        inline=False,
    )

    embed.add_field(
        name="/carta-do-dia",
        value="Revela a carta diária do ARCANA, igual para todo o servidor durante o dia.",
        inline=False,
    )

    embed.add_field(
        name="/consultar-oraculo",
        value=(
            "Realiza uma tiragem de 1, 3 ou 5 cartas "
            "e apresenta suas interpretações."
        ),
        inline=False,
    )

    embed.set_footer(text="ARCANA • Que as cartas orientem sua jornada")

    await interaction.response.send_message(embed=embed)


# ============================================================
# COMANDO /SOBRE
# ============================================================

@bot.tree.command(
    name="sobre",
    description="Conheça o projeto ARCANA.",
    guild=GUILD,
)
async def sobre(interaction: discord.Interaction):

    embed = discord.Embed(
        title="ARCANA",
        description=(
            "Um oráculo digital inspirado no universo do Tarot.\n\n"
            "O ARCANA utiliza os 78 arcanos para criar tiragens "
            "e apresentar interpretações simbólicas das cartas.\n\n"
            "Cada consulta é uma oportunidade de reflexão, "
            "autoconhecimento e descoberta."
        ),
        color=COR_SECUNDARIA,
    )

    embed.add_field(
        name="O oráculo",
        value="78 cartas • Arcanos Maiores e Menores",
        inline=False,
    )

    embed.add_field(
        name="Tiragens disponíveis",
        value="1, 3 ou 5 cartas",
        inline=False,
    )

    embed.set_footer(text="ARCANA • Conheça os símbolos")

    await interaction.response.send_message(embed=embed)


# ============================================================
# COMANDO /BIBLIOTECA
# ============================================================

@bot.tree.command(
    name="biblioteca",
    description="Explore as 78 cartas de Tarot do ARCANA.",
    guild=GUILD,
)
async def biblioteca(interaction: discord.Interaction):
    """Abre a biblioteca pública e interativa do ARCANA."""
    embed = discord.Embed(
        title="✦ ARCANA • Biblioteca dos 78 Arcanos ✦",
        description=(
            "Bem-vindo à biblioteca do Tarot.\n\n"
            "Escolha uma categoria no menu e selecione uma carta para abrir "
            "sua imagem, significado geral, simbolismo e interpretações.\n\n"
            "**22 Arcanos Maiores**\n"
            "**56 Arcanos Menores** • Copas, Ouros, Espadas e Paus"
        ),
        color=COR_NOTURNA,
    )
    embed.set_footer(text="ARCANA • Explore os símbolos, uma carta por vez")
    await interaction.response.send_message(
        embed=embed,
        view=BibliotecaView(),
    )


# ============================================================
# COMANDO /CARTA-DO-DIA
# ============================================================

@bot.tree.command(
    name="carta-do-dia",
    description="Revela a carta diária do ARCANA para todo o servidor.",
    guild=GUILD,
)
async def carta_do_dia(interaction: discord.Interaction):
    """Revela uma carta estável para todos durante o dia no fuso de Brasília."""
    agora_brasilia = datetime.now(ZoneInfo("America/Sao_Paulo"))
    data_local = agora_brasilia.date().isoformat()

    # O hash da data define carta e orientação; ninguém consegue rerrolar.
    semente = hashlib.sha256(
        f"ARCANA-CARTA-DO-DIA-{data_local}".encode("utf-8")
    ).digest()
    cartas_base = retornar_todas_as_cartas()
    if len(cartas_base) != 78:
        raise RuntimeError(
            f"O catálogo diário precisa ter 78 cartas; encontrou {len(cartas_base)}."
        )

    indice = int.from_bytes(semente[:8], "big") % len(cartas_base)
    carta_base = cartas_base[indice]
    invertida = bool(semente[8] & 1)
    orientacao = "invertida" if invertida else "normal"
    carta = dict(carta_base)
    carta["orientacao"] = orientacao
    significado = carta.get(orientacao) or carta.get("normal", "")
    codigo = codigo_imagem_carta(carta)

    embed = discord.Embed(
        title="✦ ARCANA • Carta do Dia ✦",
        description=(
            f"**{data_local.split('-')[2]}/{data_local.split('-')[1]}/{data_local.split('-')[0]}**"
            " • Uma mesma mensagem para todo o servidor.\n\n"
            f"## {carta.get('nome', 'Carta sem nome')}\n"
            f"**Posição:** {'Invertida' if invertida else 'Normal'}"
        ),
        color=COR_NOTURNA,
    )

    embed.add_field(
        name="✧ Significado",
        value=str(significado or "A biblioteca ainda não possui um significado para esta carta.")[:1024],
        inline=False,
    )

    palavras = carta.get("keywords") or []
    if isinstance(palavras, str):
        palavras = [p.strip() for p in palavras.split(",") if p.strip()]
    simbolismo = ", ".join(str(p) for p in palavras[:8]) or "Os símbolos desta carta convidam à contemplação."
    embed.add_field(name="☾ Simbolismo", value=simbolismo[:1024], inline=False)

    energia = (
        "A energia do dia favorece acolher os temas desta carta e observar como eles aparecem nas pequenas escolhas."
        if not invertida else
        "A energia do dia pede atenção aos excessos e bloqueios ligados a esta carta, com espaço para rever caminhos."
    )
    embed.add_field(name="✦ Energia do dia", value=energia, inline=False)

    reflexao = (
        "Que aspecto da sua rotina ou dos seus pensamentos conversa com a mensagem desta carta?"
    )
    conselho = (
        "Leve o significado como um convite à reflexão; escolha uma atitude consciente e possível para hoje."
    )
    embed.add_field(name="🌙 Reflexão", value=reflexao, inline=False)
    embed.add_field(name="🔮 Conselho", value=conselho, inline=False)
    embed.set_footer(
        text="ARCANA • A carta é definida pela data de Brasília e muda à meia-noite."
    )

    # Responde imediatamente para evitar que o download da imagem expire a interação.
    await interaction.response.defer()
    arquivos = await baixar_imagens_discord([codigo]) if codigo else {}
    arquivo = arquivos.get(codigo) if codigo else None
    if arquivo is not None:
        embed.set_image(url=f"attachment://{arquivo.filename}")
        await interaction.followup.send(embed=embed, file=arquivo)
    else:
        # Mantém uma imagem incorporada como alternativa caso o download falhe.
        if codigo:
            embed.set_image(url=f"{BASE_IMAGENS}{codigo}.jpg")
        await interaction.followup.send(embed=embed)


# ============================================================
# COMANDO /CONSULTAR-ORACULO
# ============================================================

@bot.tree.command(
    name="consultar-oraculo",
    description="Consulte o oráculo com uma tiragem contextual de Tarot.",
    guild=GUILD,
)
@app_commands.describe(
    pergunta="Escreva a pergunta que deseja levar ao oráculo.",
    quantidade="Escolha quantas cartas deseja retirar.",
    com_orientacao="Considerar cartas normais e invertidas."
)
@app_commands.choices(
    quantidade=[
        app_commands.Choice(name="1 carta", value=1),
        app_commands.Choice(name="3 cartas", value=3),
        app_commands.Choice(name="5 cartas", value=5),
    ]
)
async def consultar_oraculo(
    interaction: discord.Interaction,
    pergunta: str,
    quantidade: app_commands.Choice[int],
    com_orientacao: bool = True,
):
    # Reconhece a interação imediatamente, antes de qualquer processamento.
    # Se o Discord já tiver expirado/rejeitado o token, registra o diagnóstico
    # e encerra sem tentar enviar uma segunda resposta inválida.
    idade_interacao = (
        discord.utils.utcnow() - interaction.created_at
    ).total_seconds()
    try:
        await interaction.response.defer(thinking=True, ephemeral=True)
        print(
            f"[ORACULO] Interação reconhecida; ID={interaction.id}; "
            f"idade={idade_interacao:.2f}s."
        )
    except discord.NotFound as erro:
        print(
            "[ORACULO] Discord rejeitou a interação antes do defer. "
            f"ID={interaction.id}; idade={idade_interacao:.2f}s; "
            f"expirada={interaction.is_expired()}; erro={erro}. "
            "Verifique atraso no recebimento/event loop e se há outra "
            "instância usando o mesmo token."
        )
        return
    except discord.HTTPException as erro:
        print(
            "[ORACULO] Falha HTTP ao reconhecer a interação. "
            f"ID={interaction.id}; idade={idade_interacao:.2f}s; erro={erro}"
        )
        return

    numero_cartas = quantidade.value
    pergunta = pergunta.strip()

    if not pergunta:
        await interaction.followup.send(
            embed=criar_embed_erro("Escreva uma pergunta antes de consultar o oráculo."),
            ephemeral=True,
        )
        return

    try:
        resultado = sortear_cartas(
            quantidade=numero_cartas,
            com_orientacao=com_orientacao,
        )
        cartas_sorteadas = preparar_lista_cartas(resultado)
        if len(cartas_sorteadas) != numero_cartas:
            raise ValueError(
                f"O sorteio retornou {len(cartas_sorteadas)} carta(s), "
                f"mas foram solicitadas {numero_cartas}."
            )

        cartas = [normalizar_carta(carta) for carta in cartas_sorteadas]
        embeds = []

        abertura = discord.Embed(
            title="✦ ARCANA • Consulta ao Oráculo ✦",
            description=(
                f"**Sua pergunta**\n{discord.utils.escape_markdown(pergunta[:900])}\n\n"
                f"Uma tiragem de **{len(cartas)} carta(s)** foi revelada. "
                "Leia cada posição como parte de uma mesma reflexão."
            ),
            color=COR_PRINCIPAL,
        )
        abertura.set_footer(text="ARCANA • Tarot para reflexão e autoconhecimento")
        embeds.append(abertura)

        if numero_cartas == 1:
            posicoes = ["Energia central • reflexão e conselho"]
        elif numero_cartas == 3:
            posicoes = ["Situação", "Desafio ou influência", "Conselho e direção possível"]
        else:
            posicoes = [
                "Contexto", "Situação atual", "Obstáculo",
                "Caminho possível", "Conselho"
            ]

        interpretacoes, sintese, reflexao = gerar_interpretacao_contextual(
            pergunta, cartas, posicoes
        )
        codigos = [codigo_imagem_carta(carta) for carta in cartas]
        if any(not codigo for codigo in codigos):
            raise ValueError("Uma ou mais cartas não possuem código de imagem válido.")

        imagens = await baixar_imagens_discord(codigos)
        arquivos_imagem = [
            arquivo for arquivo in imagens.values() if arquivo is not None
        ]

        for indice, carta in enumerate(cartas):
            codigo = codigos[indice]
            titulo = f"{indice + 1} • {posicoes[indice]} — {carta['nome']}"
            if carta["naipe"]:
                titulo += f" ({carta['naipe']})"

            corpo = (
                f"**Orientação:** {carta['orientacao']}\n\n"
                f"{interpretacoes[indice]}"
            )
            card_embed = discord.Embed(
                title=titulo[:256],
                description=corpo[:4000],
                color=(
                    COR_NOTURNA
                    if "invert" in normalizar_chave(carta["orientacao"])
                    or "revers" in normalizar_chave(carta["orientacao"])
                    else COR_SECUNDARIA
                ),
            )
            card_embed.set_footer(
                text=f"ARCANA • Posição {indice + 1} de {len(cartas)}"
            )

            arquivo = imagens.get(codigo)
            if arquivo is not None:
                card_embed.set_image(url=f"attachment://arcana_{codigo}.jpg")
            else:
                # Fallback para o CDN público caso o download temporário falhe.
                card_embed.set_image(url=f"{BASE_IMAGENS}{codigo}.jpg")
                card_embed.add_field(
                    name="Imagem",
                    value="A imagem será carregada pelo link público.",
                    inline=False,
                )

            embeds.append(card_embed)

        fechamento = discord.Embed(
            title="✧ Síntese da leitura",
            description=(
                f"**Interpretação da tiragem**\n{sintese}\n\n"
                f"{reflexao}\n\n"
                "O Tarot é uma ferramenta simbólica de reflexão, não uma previsão garantida."
            ),
            color=COR_SECUNDARIA,
        )
        fechamento.set_footer(text="ARCANA • Que a reflexão ilumine seu caminho")
        embeds.append(fechamento)

        # O Discord limita cada mensagem a 6.000 caracteres somados em embeds.
        # Envia cada embed separadamente para que a tiragem completa não ultrapasse
        # esse limite agregado. Cada carta recebe seu próprio anexo de imagem.
        await interaction.followup.send(embed=abertura, ephemeral=True)

        for indice, card_embed in enumerate(embeds[1:-1]):
            arquivo = imagens.get(codigos[indice])
            if arquivo is not None:
                await interaction.followup.send(
                    embed=card_embed,
                    file=arquivo,
                    ephemeral=True,
                )
            else:
                await interaction.followup.send(
                    embed=card_embed,
                    ephemeral=True,
                )

        await interaction.followup.send(embed=fechamento, ephemeral=True)

    except Exception as erro:
        print(
            "[ERRO] Falha no comando consultar-oraculo: "
            f"{type(erro).__name__}: {erro}"
        )
        await interaction.followup.send(
            embed=criar_embed_erro(
                "Não foi possível concluir sua consulta. "
                "Tente novamente em alguns instantes."
            ),
            ephemeral=True,
        )


# ============================================================
# TRATAMENTO GLOBAL DE ERROS DOS SLASH COMMANDS
# ============================================================

@bot.tree.error
async def tratar_erro_comando(
    interaction: discord.Interaction,
    erro: app_commands.AppCommandError,
):

    print(
        "[ERRO DE COMANDO] "
        f"{type(erro).__name__}: {erro}"
    )
    print("[ERRO DE COMANDO] Traceback completo:")
    traceback.print_exception(type(erro), erro, erro.__traceback__)

    # Interações expiradas não aceitam novas respostas ou followups.
    if interaction.is_expired():
        print("[ERRO DE COMANDO] A interação expirou antes da resposta.")
        return

    embed = criar_embed_erro(
        "Ocorreu um erro ao executar este comando. "
        "Tente novamente em alguns instantes."
    )

    try:
        if interaction.response.is_done():
            await interaction.followup.send(
                embed=embed,
                ephemeral=True,
            )
        else:
            await interaction.response.send_message(
                embed=embed,
                ephemeral=True,
            )

    except discord.HTTPException as erro_envio:
        print(f"Não foi possível enviar a mensagem de erro: {erro_envio}")


# ============================================================
# INICIALIZAÇÃO
# ============================================================

if not TOKEN:
    raise RuntimeError(
        "A variável de ambiente DISCORD_TOKEN não foi encontrada. "
        "Configure DISCORD_TOKEN no arquivo .env ou nas variáveis de ambiente da hospedagem."
    )

bot.run(TOKEN)

