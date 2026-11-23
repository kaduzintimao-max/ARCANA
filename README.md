# ARCANA — hospedagem na Enzonic

## Arquivos do bot

- `bot.py`: arquivo principal; inicia a conexão com o Discord.
- `cartas.py`: catálogo e funções das 78 cartas.
- `requirements.txt`: dependências Python.

## Configuração na Enzonic

1. Selecione o runtime Python 3.11 (Python 3.10 ou superior).
2. Envie os três arquivos acima para a pasta principal do servidor.
3. Instale as dependências com `pip install -r requirements.txt`, caso o painel não faça isso automaticamente.
4. Na área de variáveis de ambiente / Startup, crie `DISCORD_TOKEN` e coloque o token do bot como valor. Não coloque o token neste arquivo nem no GitHub.
5. Configure o comando de inicialização como:

   ```bash
   python bot.py
   ```

6. Inicie o servidor e confira no console se aparece a mensagem de conexão do ARCANA.

## Observações

- O código usa `DISCORD_TOKEN` por variável de ambiente.
- As imagens das cartas são obtidas de um repositório público pela internet; não há uma pasta local de imagens exigida pelo código atual.
- `cartas.py` precisa ficar na mesma pasta de `bot.py`.
- O projeto usa `zoneinfo` e anotações de tipo modernas; por isso, use Python 3.10 ou superior.
- Não envie arquivos `.env`, tokens, pastas `__pycache__` ou ambientes virtuais.
