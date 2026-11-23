# ARCANA — hospedagem na DISCloud

## Arquivos do projeto

- `bot.py`: arquivo principal; inicia o bot do Discord.
- `cartas.py`: catálogo e funções das 78 cartas.
- `requirements.txt`: dependências Python.
- `discloud.config`: configuração de deploy da DISCloud.
- `.discloudignore`: exclui caches e ambientes virtuais do pacote.
- `.env.example`: modelo da variável de ambiente (não contém token).
- `.gitignore`: impede que o `.env` local seja enviado ao Git.

## Preparação do token

1. Copie `.env.example` e renomeie a cópia para `.env`.
2. Abra `.env` e substitua o texto de exemplo pelo token do bot:
   `DISCORD_TOKEN=SEU_TOKEN`
3. Nunca envie o arquivo `.env` ao GitHub, nem compartilhe seu conteúdo.
4. Para o deploy por arquivo ZIP, inclua o `.env` somente no ZIP enviado à DISCloud. O `.gitignore` protege o arquivo contra commit no Git.

O `bot.py` carrega o `.env` com `python-dotenv` e continua aceitando `DISCORD_TOKEN` como variável de ambiente já configurada no servidor.

## Deploy na DISCloud

1. Comprima o conteúdo da raiz do projeto, de modo que `discloud.config`, `bot.py`, `cartas.py` e `requirements.txt` fiquem diretamente na raiz do ZIP (não dentro de uma pasta extra).
2. Inclua o arquivo `.env` preparado para o deploy, mas não o publique no GitHub.
3. Envie o ZIP pelo Dashboard da DISCloud.
4. A configuração define:
   - Tipo: `bot`
   - Arquivo principal: `bot.py`
   - Build: `pip install -r requirements.txt`
   - Inicialização: `python bot.py`
   - Python: `3.11`
   - RAM configurada: `100 MB` (limite do plano Free)
5. Confira o console da aplicação para confirmar a conexão com o Discord.

## Dependências

- `discord.py`: integração com a API do Discord.
- `aiohttp`: downloads assíncronos das imagens das cartas.
- `python-dotenv`: leitura segura do arquivo `.env`.
- `tzdata`: garante a base de fusos horários usada pela carta diária.

## Cartas e imagens

As 78 cartas e seus significados ficam em `cartas.py`. As imagens são baixadas em tempo de execução do repositório público configurado em `bot.py`; não existe uma pasta local de imagens necessária no projeto atual. A hospedagem precisa permitir acesso externo à internet para carregar essas imagens.

## Observações

- Mantenha `bot.py` e `cartas.py` na mesma pasta.
- Não envie `.git`, `__pycache__`, `venv` ou `.venv`.
- O plano Free da DISCloud lista 100 MB de RAM e limite de 1 bot. O uso real de memória deve ser acompanhado após a primeira inicialização.
- A configuração não ativa `AUTORESTART`, pois a documentação informa que esse recurso exige Platinum ou superior.
- O código atual registra `/consultar-oraculo` (sem acento) e não registra um comando slash separado chamado `/carta`. Não alterei os comandos nesta preparação.
