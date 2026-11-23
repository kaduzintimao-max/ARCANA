
import os
import io
import asyncio
import unicodedata
import aiohttp
from collections.abc import Mapping
from typing import Any

import discord
from discord import app_commands
from discord.ext import commands

from cartas import sortear_cartas, retornar_todas_as_cartas, verificar_banco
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
    Combina o significado completo da biblioteca com a pergunta, a posição,
    a orientação e as relações entre as cartas. Não usa serviços externos.
    """
    pergunta_limpa = " ".join(str(pergunta).split()).strip()
    pergunta_norm = normalizar_chave(pergunta_limpa)

    categorias = {
        "vínculos e reciprocidade": ("amor", "relacao", "relacion", "amizad", "parceria", "uniao", "reciprocidade", "familia", "acolhimento", "namor", "casal"),
        "comunicação e clareza": ("comunicacao", "conversa", "verdade", "clareza", "expressao", "mensagem", "escuta", "dialogo"),
        "ação e iniciativa": ("acao", "iniciativa", "coragem", "movimento", "lideranca", "criatividade", "manifestacao"),
        "equilíbrio e limites": ("equilibrio", "limite", "moderacao", "justica", "controle", "harmonia", "autocontrole"),
        "mudança e transformação": ("mudanca", "transformacao", "fim", "recomeco", "renovacao", "transicao", "libertacao"),
        "segurança e estabilidade": ("seguranca", "estabilidade", "estrutura", "planejamento", "responsabilidade", "constancia", "confianca"),
        "crescimento e aprendizado": ("crescimento", "aprendizado", "estudo", "dedicacao", "desenvolvimento", "experiencia", "aperfeicoamento"),
        "emoções e intuição": ("emocao", "intuicao", "sensibilidade", "sentimento", "sonho", "subconsciente", "esperanca", "medo"),
        "conflito e resistência": ("conflito", "desafio", "tensao", "obstaculo", "resistencia", "competicao", "defesa"),
        "autonomia e reconhecimento": ("independencia", "autonomia", "reconhecimento", "valor", "sucesso", "realizacao", "prosperidade"),
    }

    def palavras_da(carta):
        valores = carta.get("keywords", [])
        if isinstance(valores, str):
            valores = [p.strip() for p in valores.split(",")]
        return [str(p).strip() for p in valores if str(p).strip()][:8]

    def categorias_da(carta):
        texto = normalizar_chave(" ".join(palavras_da(carta)))
        return {
            nome for nome, termos in categorias.items()
            if any(termo in texto for termo in termos)
        }

    def invertida(carta):
        orientacao = normalizar_chave(carta.get("orientacao", ""))
        return "invert" in orientacao or "revers" in orientacao

    def significado_base(carta):
        texto = " ".join(str(carta.get("significado", "")).split()).strip()
        if not texto:
            return "A biblioteca não possui um texto de significado para esta carta."
        # Preserva a explicação original da carta, selecionando até duas frases.
        frases = re.split(r"(?<=[.!?])\\s+", texto)
        escolhidas = [frase.strip() for frase in frases if frase.strip()][:2]
        resumo = " ".join(escolhidas) if escolhidas else texto
        if len(resumo) > 620:
            resumo = resumo[:617].rsplit(" ", 1)[0] + "..."
        return resumo

    total = len(cartas)
    if total == 1:
        papeis = ["tema central"]
    elif total == 3:
        papeis = ["situação", "desafio ou influência", "conselho"]
    else:
        papeis = ["contexto", "situação atual", "obstáculo", "caminho possível", "conselho"]

    leituras = []
    for i, carta in enumerate(cartas):
        papel = papeis[i]
        termos = palavras_da(carta)
        base = significado_base(carta)
        termos_txt = ", ".join(termos) if termos else "os símbolos apresentados"
        categorias_carta = categorias_da(carta)

        if papel in ("situação", "situação atual", "contexto", "tema central"):
            aplicacao = (
                f"Considerando a sua pergunta — **{pergunta_limpa}** —, "
                f"esta carta representa o cenário inicial. O significado de "
                f"{carta['nome']} destaca {termos_txt}; pense em como isso aparece "
                "na situação que você descreveu, sem presumir fatos que não foram informados."
            )
        elif papel in ("desafio ou influência", "obstáculo"):
            aplicacao = (
                f"Na pergunta **{pergunta_limpa}**, esta carta ocupa a posição de "
                f"{papel}. Portanto, o significado de {carta['nome']} aponta um aspecto "
                f"que pode dificultar ou influenciar a situação: {termos_txt}. "
                "Observe se esse padrão realmente está presente nos acontecimentos."
            )
        elif papel == "caminho possível":
            aplicacao = (
                f"Em relação à pergunta **{pergunta_limpa}**, esta carta sugere "
                f"uma possibilidade de ação ligada a {termos_txt}. Ela apresenta "
                "um caminho para considerar, não uma garantia de resultado."
            )
        else:
            aplicacao = (
                f"Como conselho para a pergunta **{pergunta_limpa}**, "
                f"{carta['nome']} convida a trabalhar conscientemente "
                f"os aspectos de {termos_txt}. A orientação é refletir sobre "
                "como aplicar esse aprendizado na situação real."
            )

        if invertida(carta):
            orientacao = (
                " **Orientação invertida:** o significado invertido da biblioteca "
                "é a base desta leitura. Seus temas podem estar bloqueados, em excesso "
                "ou precisando de revisão; isso não significa automaticamente um resultado ruim."
            )
        else:
            orientacao = (
                " **Orientação normal:** o significado normal da biblioteca é a base "
                "desta leitura, destacando recursos, movimentos ou qualidades que podem "
                "ser reconhecidos e desenvolvidos."
            )

        if i == 0:
            relacao = " Esta carta abre a tiragem e estabelece o primeiro ponto da narrativa."
        else:
            anteriores = categorias_da(cartas[i - 1])
            comuns = categorias_carta & anteriores
            if comuns:
                relacao = (
                    f" **Ligação com {cartas[i - 1]['nome']}:** as duas cartas compartilham "
                    f"os temas de {', '.join(sorted(comuns))}. A repetição reforça esse "
                    "assunto como parte importante da pergunta."
                )
            elif invertida(cartas[i - 1]) != invertida(carta):
                relacao = (
                    f" **Ligação com {cartas[i - 1]['nome']}:** existe um contraste "
                    "entre as orientações. A combinação pode representar tensão entre "
                    "um recurso disponível e algo que precisa ser revisto."
                )
            else:
                relacao = (
                    f" **Ligação com {cartas[i - 1]['nome']}:** esta carta acrescenta "
                    "outro aspecto à leitura. Considere como os dois significados "
                    "se complementam dentro da pergunta."
                )

        leituras.append(
            f"**{papel.capitalize()} — {carta['nome']}**\n"
            f"**Significado da biblioteca:** {base}\n\n"
            f"**Aplicação à sua pergunta:** {aplicacao}{orientacao}{relacao}"
        )

    contagem = {}
    for carta in cartas:
        for categoria in categorias_da(carta):
            contagem[categoria] = contagem.get(categoria, 0) + 1
    temas_repetidos = [nome for nome, qtd in contagem.items() if qtd >= 2]
    nomes = " → ".join(carta["nome"] for carta in cartas)

    if len(cartas) == 1:
        sintese = (
            f"A carta **{nomes}** é o eixo simbólico da pergunta "
            f"**{pergunta_limpa}**. O significado original e sua orientação "
            "foram aplicados ao tema apresentado; use essa leitura para refletir "
            "sobre o que os fatos confirmam e qual atitude está ao seu alcance."
        )
    else:
        if temas_repetidos:
            eixo = ", ".join(sorted(temas_repetidos))
            combinacao = (
                f"Os temas que mais se repetem são **{eixo}**, funcionando como "
                "fio condutor da combinação."
            )
        else:
            combinacao = (
                "As cartas destacam eixos diferentes; a combinação pede que você "
                "considere como esses aspectos se influenciam dentro da mesma questão."
            )

        sintese = (
            f"Para a pergunta **{pergunta_limpa}**, a sequência **{nomes}** deve ser "
            f"entendida em conjunto. {combinacao} A primeira posição apresenta o "
            "cenário, as posições intermediárias mostram influências e desafios, "
            "e a última oferece uma direção de reflexão. A síntese considera os "
            "significados individuais, as orientações e as relações entre as cartas; "
            "não é uma previsão garantida."
        )

    conselho = (
        "Confronte a interpretação com os acontecimentos concretos. Considere "
        "o que depende de você, respeite os limites das outras pessoas e use "
        "a leitura como reflexão — não como certeza sobre o futuro."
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

