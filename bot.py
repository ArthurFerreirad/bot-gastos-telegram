import os
from collections import defaultdict
from datetime import datetime

import gspread
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (ApplicationBuilder, CommandHandler, ContextTypes,
                          MessageHandler, filters)

load_dotenv()
TOKEN = os.environ["TELEGRAM_TOKEN"]
ALLOWED_ID = int(os.environ["ALLOWED_USER_ID"])
SHEET_NAME = os.environ.get("SHEET_NAME", "Controle de gastos")

sheet = gspread.service_account(filename="credentials.json") \
    .open(SHEET_NAME).sheet1


def parse_valor(txt):
    t = txt.lower().replace("r$", "").replace("$", "").replace(" ", "")
    sinal = t[0] if t and t[0] in "+-" else None
    t = t.lstrip("+-")
    if "," in t:
        t = t.replace(".", "").replace(",", ".")
    elif t.count(".") == 1 and len(t.split(".")[1]) != 3:
        pass  # ponto como decimal
    else:
        t = t.replace(".", "")
    return sinal, float(t)


def brl(valor):
    s = f"{valor:,.2f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def ler_lancamentos():
    itens = []
    for linha in sheet.get_all_values()[1:]:  # pula o cabeçalho
        try:
            data = datetime.strptime(linha[0].strip(), "%d/%m/%Y")
            sinal, v = parse_valor(linha[2].strip())
            valor = -v if sinal == "-" else v
        except (ValueError, IndexError):
            continue
        itens.append((data, linha[1].strip().lower() or "-", valor))
    return itens


def escolher_mes(args):
    if args:
        try:
            mes, ano = args[0].split("/")
            return int(mes), int(ano)
        except ValueError:
            return None
    hoje = datetime.now()
    return hoje.month, hoje.year


def montar_resumo(mes, ano, detalhado):
    itens = [i for i in ler_lancamentos()
             if i[0].month == mes and i[0].year == ano]
    if not itens:
        return f"sem lançamentos em {mes:02d}/{ano}."
    entradas = sum(v for _, _, v in itens if v > 0)
    gastos = -sum(v for _, _, v in itens if v < 0)
    saldo = entradas - gastos
    texto = (f"resumo {mes:02d}/{ano}\n"
             f"entradas: r$ {brl(entradas)}\n"
             f"gastos: r$ {brl(gastos)}\n"
             f"saldo: r$ {brl(saldo)}")
    if detalhado:
        por_desc = defaultdict(float)
        for _, desc, v in itens:
            if v < 0:
                por_desc[desc] += -v
        if por_desc:
            texto += "\n\nmaiores gastos:"
            ordenados = sorted(por_desc.items(), key=lambda x: -x[1])[:10]
            for desc, v in ordenados:
                texto += f"\n- {desc}: r$ {brl(v)}"
    return texto


def comando_resumo(detalhado):
    async def handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if update.effective_user.id != ALLOWED_ID:
            return
        periodo = escolher_mes(context.args)
        if periodo is None:
            await update.message.reply_text("use /saldo ou /saldo 11/2026")
            return
        await update.message.reply_text(montar_resumo(*periodo, detalhado))
    return handler


async def registrar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ALLOWED_ID:
        return
    texto = update.message.text.strip().lower()
    descricao, _, valor_txt = texto.rpartition(":")
    try:
        sinal, valor = parse_valor(valor_txt.strip())
    except ValueError:
        await update.message.reply_text(
            "não entendi. exemplos: padaria: 60,00 ou salário: +3.000,00")
        return
    entrada = sinal == "+"
    tipo = "entrada" if entrada else "gasto"
    valor_final = valor if entrada else -valor
    sheet.append_row([datetime.now().strftime("%d/%m/%Y"),
                      descricao.strip() or "-", valor_final, tipo])
    await update.message.reply_text(f"registrado: {tipo} de r$ {brl(valor)}")


app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("saldo", comando_resumo(False)))
app.add_handler(CommandHandler("relatorio", comando_resumo(True)))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, registrar))
app.run_polling()