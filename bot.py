
import os
import io
import unicodedata
import aiohttp
from collections.abc import Mapping
from typing import Any

import discord
from discord import app_commands
from discord.ext import commands

from cartas import sortear_cartas
import re
import traceback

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




async def baixar_imagem_discord(url: str, nome_arquivo: str):
    """Baixa a arte e a envia como anexo, com fallback para URL externa."""
    timeout = aiohttp.ClientTimeout(total=15, connect=7)
    try:
        async with aiohttp.ClientSession(timeout=timeout) as sessao:
            async with sessao.get(url) as resposta:
                if resposta.status != 200:
                    print(f"[IMAGEM] HTTP {resposta.status}: {url}")
                    return None
                dados = await resposta.read()
                if not dados.startswith(b"\xff\xd8"):
                    print(f"[IMAGEM] Arquivo não é JPEG: {url}")
                    return None
                return discord.File(io.BytesIO(dados), filename=nome_arquivo)
    except Exception as erro:
        print(f"[IMAGEM] Falha no download: {type(erro).__name__}: {erro}")
        return None


def gerar_interpretacao_contextual(pergunta: str, cartas: list, posicoes: list):
    """Constrói uma leitura orientada pela pergunta, posição e palavras-chave das cartas."""
    pergunta_limpa = " ".join(pergunta.split())
    q = pergunta_limpa.lower()

    if re.search(r"amor|namor|relacion|crush|paix|sentimental|amizad|casal", q):
        contexto = "essa relação e a forma como ela está sendo vivida"
        focos = {
            "situacao": "observe a dinâmica atual entre as pessoas, especialmente o que está sendo demonstrado por atitudes",
            "desafio": "o ponto delicado pode estar na comunicação, na reciprocidade ou em expectativas que não foram alinhadas",
            "conselho": "priorize uma conversa honesta, respeito aos limites e sinais concretos de reciprocidade",
        }
    elif re.search(r"escol|decid|devo|vale a pena|caminho|futuro|mudar|mudança", q):
        contexto = "a escolha ou mudança que você está considerando"
        focos = {
            "situacao": "identifique o que já está acontecendo e quais motivos sustentam essa escolha",
            "desafio": "avalie o que pode estar dificultando a decisão: receio, pressa, falta de informação ou apego ao conhecido",
            "conselho": "compare consequências reais e escolha um próximo passo que esteja sob seu controle",
        }
    elif re.search(r"estud|prova|escola|faculdade|curso|trabalh|emprego|carreira|dinheiro|finance", q):
        contexto = "a situação de estudos, trabalho ou organização material mencionada"
        focos = {
            "situacao": "considere como sua preparação, rotina e recursos estão influenciando o cenário",
            "desafio": "observe possíveis dificuldades de constância, planejamento ou pressão externa",
            "conselho": "transforme a leitura em uma ação prática e alcançável, em vez de esperar uma mudança automática",
        }
    elif re.search(r"famíl|pais|mãe|mae|pai|casa|irm", q):
        contexto = "a convivência familiar descrita na pergunta"
        focos = {
            "situacao": "observe os papéis, necessidades e expectativas presentes nessa convivência",
            "desafio": "o atrito pode envolver limites, responsabilidades ou dificuldade de escuta",
            "conselho": "busque diálogo respeitoso e limites claros, sem assumir sozinho a responsabilidade por tudo",
        }
    elif re.search(r"ansied|medo|triste|sent|emoç|emoc|confus|feliz| autoestima|insegur", q):
        contexto = "a experiência emocional que você descreveu"
        focos = {
            "situacao": "reconheça o que está ocupando mais espaço nos seus pensamentos e sentimentos",
            "desafio": "diferencie o que você sente, o que teme e o que os fatos realmente mostram",
            "conselho": "procure apoio e atitudes concretas que tragam clareza, sem tratar a carta como diagnóstico",
        }
    else:
        contexto = "a situação específica que você trouxe ao oráculo"
        focos = {
            "situacao": "identifique qual aspecto da situação está mais ativo neste momento",
            "desafio": "observe o fator que pede atenção, revisão ou uma conversa mais clara",
            "conselho": "concentre-se no próximo passo possível e no que depende das suas escolhas",
        }

    def palavras_da(carta):
        ks = carta.get("keywords", [])
        if isinstance(ks, str):
            ks = [p.strip() for p in ks.split(",")]
        return [str(p).strip().lower() for p in ks if str(p).strip()][:5]

    def esta_invertida(carta):
        orientacao = carta.get("orientacao", "").lower()
        return "invert" in orientacao or "revers" in orientacao

    def papel_da_posicao(i, total):
        if total == 1:
            return "situacao"
        if total == 3:
            return ("situacao", "desafio", "conselho")[i]
        return ("situacao", "situacao", "desafio", "conselho", "conselho")[i]

    leituras = []
    for i, carta in enumerate(cartas):
        papel = papel_da_posicao(i, len(cartas))
        chaves = palavras_da(carta)
        tema_carta = ", ".join(chaves) if chaves else "o simbolismo desta carta"
        invertida = esta_invertida(carta)

        if invertida:
            leitura_orientacao = (
                "Como saiu invertida, esses temas podem estar bloqueados, em excesso "
                "ou sendo vividos de uma forma que precisa ser revista. "
            )
        else:
            leitura_orientacao = (
                "Como saiu na posição normal, esses temas aparecem como recursos "
                "ou movimentos que podem ser reconhecidos e desenvolvidos. "
            )

        if papel == "situacao":
            aplicacao = focos["situacao"]
        elif papel == "desafio":
            aplicacao = focos["desafio"]
        else:
            aplicacao = focos["conselho"]

        if i:
            anteriores = set(palavras_da(cartas[i - 1]))
            em_comum = [p for p in chaves if p in anteriores]
            if em_comum:
                conexao = (
                    f"Ela se conecta à carta anterior pelo tema de {', '.join(em_comum[:2])}, "
                    "mostrando que esse assunto atravessa a tiragem. "
                )
            elif esta_invertida(carta) != esta_invertida(cartas[i - 1]):
                conexao = (
                    "Em relação à carta anterior, surge um contraste: o que antes fluía "
                    "pode encontrar resistência, ou um bloqueio pode começar a ser percebido. "
                )
            else:
                conexao = (
                    "Ela acrescenta uma camada diferente à carta anterior, "
                    "em vez de repetir a mesma mensagem. "
                )
        else:
            conexao = "Esta carta abre a leitura e define o primeiro ponto de atenção. "

        leituras.append(
            f"**{posicoes[i]} — {carta['nome']}**\n"
            f"Pensando na sua pergunta sobre {contexto}, os temas desta carta "
            f"({tema_carta}) colocam em foco o seguinte: {aplicacao}. "
            f"{leitura_orientacao}{conexao}"
        )

    nomes = " → ".join(c["nome"] for c in cartas)
    if len(cartas) == 1:
        sintese = (
            f"**{nomes}** é o símbolo central para refletir sobre {contexto}. "
            "A leitura destaca o tema apresentado pela carta; ela não determina "
            "um resultado nem substitui os fatos da situação."
        )
    else:
        sintese = (
            f"A sequência **{nomes}** deve ser lida como uma história sobre {contexto}: "
            "a primeira carta mostra o cenário, as cartas seguintes acrescentam "
            "tensões e possibilidades, e a última aponta uma atitude a considerar. "
            "O elo entre elas é mais importante do que interpretar cada carta isoladamente."
        )

    conselho = (
        "Use os símbolos para organizar suas ideias, confronte a leitura com o que "
        "realmente está acontecendo e mantenha autonomia sobre suas decisões."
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

        interpretacoes, sintese, reflexao = gerar_interpretacao_contextual(
            pergunta, cartas, posicoes
        )
        arquivos_imagem = []
        for indice, carta in enumerate(cartas):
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
            url_imagem = f"{BASE_IMAGENS}{codigo}.jpg"
            arquivo = await baixar_imagem_discord(
                url_imagem, f"arcana_{codigo}.jpg"
            )
            if arquivo is not None:
                arquivos_imagem.append(arquivo)
                card_embed.set_image(url=f"attachment://arcana_{codigo}.jpg")
            else:
                card_embed.set_image(url=url_imagem)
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

        if arquivos_imagem:
            await interaction.followup.send(embeds=embeds, files=arquivos_imagem)
        else:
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
        "Configure o token nos Secrets do GitHub Codespaces."
    )

bot.run(TOKEN)

