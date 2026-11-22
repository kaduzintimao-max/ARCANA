
import os
import unicodedata
from collections.abc import Mapping
from typing import Any

import discord
from discord import app_commands
from discord.ext import commands

from cartas import sortear_cartas
import re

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
            "significado",
            "meaning",
            "interpretacao",
            "descricao",
            "description",
            "mensagem",
            "texto",
        ),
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
        """Registra os comandos diretamente no servidor configurado."""

        try:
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
    await interaction.response.defer(thinking=True)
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

        palavras_por_carta = []
        for indice, carta in enumerate(cartas):
            palavras = carta.get("keywords", [])
            if isinstance(palavras, str):
                palavras = [p.strip() for p in palavras.split(",") if p.strip()]
            palavras = [str(p) for p in palavras][:8]
            palavras_por_carta.append(palavras)

            titulo = f"{indice + 1} • {posicoes[indice]} — {carta['nome']}"
            if carta["naipe"]:
                titulo += f" ({carta['naipe']})"

            corpo = (
                f"**Orientação:** {carta['orientacao']}\n"
                f"**Palavras-chave:** {', '.join(palavras) if palavras else '—'}\n\n"
                f"**Significado nesta posição**\n{carta['significado'][:850]}"
            )
            card_embed = discord.Embed(
                title=titulo[:256],
                description=corpo[:4000],
                color=COR_SECUNDARIA if "invert" not in carta["orientacao"].lower() else COR_NOTURNA,
            )
            card_embed.set_footer(text=f"ARCANA • Posição {indice + 1} de {len(cartas)}")

            # O serviço usa códigos próprios para cada carta:
            # Arcanos Maiores: ar00..ar21.
            # Arcanos Menores: naipe + ac, 02..10, pa, kn, qu ou ki.
            # O Ás NÃO é "01" e as figuras NÃO são numeradas de 11 a 14.
            naipe = unicodedata.normalize(
                "NFKD", carta.get("naipe", "")
            ).encode("ascii", "ignore").decode("ascii").strip().lower()

            try:
                numero = int(carta.get("numero", -1))
            except (TypeError, ValueError):
                numero = -1

            if naipe in ("arcano maior", "arcanos maiores") and 0 <= numero <= 21:
                codigo = f"ar{numero:02d}"
            else:
                prefixos = {
                    "paus": "wa",
                    "copas": "cu",
                    "espadas": "sw",
                    "ouros": "pe",
                }
                sufixos = {
                    1: "ac",
                    2: "02",
                    3: "03",
                    4: "04",
                    5: "05",
                    6: "06",
                    7: "07",
                    8: "08",
                    9: "09",
                    10: "10",
                    11: "pa",
                    12: "kn",
                    13: "qu",
                    14: "ki",
                }
                prefixo = prefixos.get(naipe)
                sufixo = sufixos.get(numero)
                codigo = f"{prefixo}{sufixo}" if prefixo and sufixo else ""

            if not codigo:
                raise ValueError(
                    f"Não foi possível identificar a imagem da carta "
                    f"{carta.get('nome', 'sem nome')} ({naipe}, {numero})."
                )

            # A mesma arte é usada nas posições normal e invertida.
            # A orientação altera a leitura, não o arquivo associado à carta.
            card_embed.set_image(
                url=f"{BASE_IMAGENS}{codigo}.jpg"
            )
            embeds.append(card_embed)

        # Leitura conjunta: conecta a pergunta, posições, palavras-chave e polaridades.
        todas_palavras = [
            palavra.lower()
            for grupo in palavras_por_carta
            for palavra in grupo
        ]
        repetidas = sorted({
            palavra for palavra in todas_palavras
            if todas_palavras.count(palavra) > 1
        })

        if numero_cartas == 1:
            sintese = (
                f"A **{cartas[0]['nome']}** concentra a leitura. "
                "Relacione o significado apresentado ao ponto da sua pergunta "
                "que mais precisa de atenção; a carta funciona como convite à reflexão, "
                "não como resposta inevitável."
            )
        elif numero_cartas == 3:
            sintese = (
                f"A leitura começa com **{cartas[0]['nome']}**, que descreve o cenário; "
                f"passa por **{cartas[1]['nome']}**, que evidencia uma tensão ou influência; "
                f"e chega a **{cartas[2]['nome']}**, que oferece uma atitude possível. "
                "O conselho ganha sentido quando considera tanto o cenário quanto o desafio."
            )
        else:
            sintese = (
                f"**{cartas[0]['nome']}** apresenta o pano de fundo; "
                f"**{cartas[1]['nome']}** mostra como a situação se manifesta agora; "
                f"**{cartas[2]['nome']}** aponta o que pode dificultar o avanço; "
                f"**{cartas[3]['nome']}** sugere um caminho a considerar; "
                f"e **{cartas[4]['nome']}** fecha a leitura com um conselho. "
                "A sequência deve ser lida como uma narrativa, não como previsão fixa."
            )

        if repetidas:
            conexao = (
                "Um tema aparece mais de uma vez — **"
                + ", ".join(repetidas[:6])
                + "** — reforçando esse assunto como foco de reflexão."
            )
        else:
            conexao = (
                "As cartas trazem ênfases diferentes; compare os significados "
                "para perceber onde se complementam e onde pedem equilíbrio."
            )

        pontos_de_atencao = []
        for posicao, carta in zip(posicoes, cartas):
            trecho = carta["significado"].strip().replace("\\n", " ")
            if trecho:
                pontos_de_atencao.append(
                    f"• **{posicao}:** {trecho[:190].rstrip()} "
                )
        if pontos_de_atencao:
            conexao += "\n\n**Como os significados se aplicam às posições**\n"
            conexao += "\n".join(pontos_de_atencao)

        invertidas = sum(
            "invert" in carta["orientacao"].lower()
            or "revers" in carta["orientacao"].lower()
            for carta in cartas
        )
        if invertidas:
            conexao += (
                f" {invertidas} carta(s) saiu(íram) invertida(s), "
                "o que nesta leitura destaca bloqueios, excessos ou aspectos "
                "que merecem ser revistos."
            )

        fechamento = discord.Embed(
            title="✧ Síntese da leitura",
            description=(
                f"**Interpretação contextual**\n{sintese}\n\n"
                f"**Conexão entre as cartas**\n{conexao}\n\n"
                "**Conselho do ARCANA**\n"
                "Use os símbolos para organizar seus pensamentos, observar alternativas "
                "e escolher seus próximos passos com autonomia. O Tarot não determina "
                "o futuro nem substitui decisões informadas."
            ),
            color=COR_SECUNDARIA,
        )
        fechamento.set_footer(text="ARCANA • Que a reflexão ilumine seu caminho")
        embeds.append(fechamento)

        await interaction.followup.send(embeds=embeds)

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
        "Configure o token nos Secrets do GitHub Codespaces."
    )

bot.run(TOKEN)

