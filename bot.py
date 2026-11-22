
import os
import unicodedata
from collections.abc import Mapping
from typing import Any

import discord
from discord import app_commands
from discord.ext import commands

from cartas import sortear_cartas
import re

BASE_IMAGENS = "https://petaloverflow.github.io/tarot-api/cards/"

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
COR_SECUNDARIA = discord.Color.from_rgb(170, 130, 210)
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
    description="Consulte o oráculo com uma tiragem de Tarot.",
    guild=GUILD,
)
@app_commands.describe(
    quantidade="Escolha quantas cartas deseja retirar."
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
    quantidade: app_commands.Choice[int],
):

    await interaction.response.defer(thinking=True)

    numero_cartas = quantidade.value

    try:
        # Utiliza diretamente a função existente em cartas.py.
        resultado = sortear_cartas(
            quantidade=numero_cartas,
            com_orientacao=True,
        )

        cartas_sorteadas = preparar_lista_cartas(resultado)

        if not cartas_sorteadas:
            await interaction.followup.send(
                embed=criar_embed_erro(
                    "O sistema não retornou nenhuma carta. "
                    "Tente novamente."
                ),
                ephemeral=True,
            )
            return

        cartas = [
            normalizar_carta(carta)
            for carta in cartas_sorteadas
        ]

        embed = discord.Embed(
            title="ARCANA • Consulta ao Oráculo",
            description=(
                f"Uma tiragem de **{len(cartas)} carta(s)** "
                "foi realizada.\n\n"
                "Observe os símbolos e reflita sobre "
                "as mensagens apresentadas."
            ),
            color=COR_PRINCIPAL,
        )

        for indice, carta in enumerate(cartas, start=1):

            nome = carta["nome"]
            naipe = carta["naipe"]
            orientacao = carta["orientacao"]
            significado = carta["significado"]

            titulo = f"{indice}. {nome}"

            if naipe:
                titulo += f" • {naipe}"

            conteudo = (
                f"**Orientação:** {orientacao}\n\n"
                f"**Significado:**\n{significado}"
            )

            if len(conteudo) > 1024:
                conteudo = conteudo[:1018] + "..."

            embed.add_field(
                name=titulo[:256],
                value=conteudo,
                inline=False,
            )

        if numero_cartas == 1:
            contexto = (
                "**Tiragem de uma carta:** esta carta representa "
                "um tema central para sua reflexão."
            )

        elif numero_cartas == 3:
            contexto = (
                "**Tiragem de três cartas:** observe a relação "
                "entre os diferentes momentos, influências "
                "e possibilidades apresentados."
            )

        else:
            contexto = (
                "**Tiragem de cinco cartas:** considere o conjunto "
                "da leitura, percebendo como os diferentes "
                "aspectos se relacionam."
            )

        embed.add_field(
            name="Contextualização da tiragem",
            value=contexto,
            inline=False,
        )

        embed.set_footer(
            text="ARCANA • Tarot para reflexão e autoconhecimento"
        )

        await interaction.followup.send(embed=embed)

    except Exception as erro:
        print(
            "[ERRO] Falha no comando consultar-oraculo: "
            f"{type(erro).__name__}: {erro}"
        )

        await interaction.followup.send(
            embed=criar_embed_erro(
                "Não foi possível concluir sua consulta. "
                "Verifique o sistema de cartas e tente novamente."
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

