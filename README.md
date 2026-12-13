# Bot de gastos no Telegram

Bot de Telegram que registra entradas e gastos pessoais numa planilha do Google e gera saldo e relatório mensal.

## O que faz
- Registra lançamentos por mensagem, no formato `padaria: 60,00` (gasto) e `salário: +3.000,00` (entrada)
- Grava data, descrição, valor e tipo no Google Planilhas
- `/saldo` mostra entradas, gastos e saldo do mês
- `/relatorio` mostra o saldo e os maiores gastos do mês
- Aceita outro mês: `/saldo 11/2026`
- Só responde ao dono do bot (filtro por ID do Telegram)

## Tecnologias
Python, python-telegram-bot, gspread, Google Sheets API, python-dotenv

## Como rodar
1. Crie o bot no @BotFather e guarde o token
2. No Google Cloud, ative as APIs Google Sheets e Google Drive e crie uma conta de serviço com chave JSON (salve como `credentials.json`)
3. Crie a planilha com o cabeçalho `Data | Descrição | Valor | Tipo` e compartilhe com o e-mail da conta de serviço (Editor)
4. Crie um arquivo `.env` com este conteúdo:

       TELEGRAM_TOKEN=seu_token
       ALLOWED_USER_ID=seu_id_do_telegram
       SHEET_NAME=Controle de gastos

5. Instale e rode: `pip install -r requirements.txt` e `python bot.py`

## Segurança
O token e o `credentials.json` não ficam no repositório (estão no `.gitignore`).

## Próximos passos
- Hospedar o bot para funcionar 24h
- Categorias de gasto
- Gráficos mensais
