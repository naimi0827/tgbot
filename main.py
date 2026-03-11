import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters
from dotenv import load_dotenv
import yfinance as yf

load_dotenv()
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton('股票查詢', callback_data='stock_query')]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text('請選擇功能：', reply_markup=reply_markup)

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == 'stock_query':
        await query.edit_message_text('請輸入股票代碼，例如：2330')
        context.user_data['await_stock_code'] = True
async def handle_stock_code(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get('await_stock_code'):
        stock_code = update.message.text.strip()
        price, name = query_stock_price(stock_code)
        if price:
            await update.message.reply_text(f'{name} ({stock_code}) 即時價格：{price}')
        else:
            await update.message.reply_text('查無此股票代碼，請重新輸入。')
        context.user_data['await_stock_code'] = False
def query_stock_price(stock_code):
    ticker = f'{stock_code}.TW'
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        price = info.get('regularMarketPrice')
        name = info.get('shortName')
        if price and name:
            return price, name
    except Exception:
        pass
    return None, None

def main():
    app = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()
    # 英文指令呼叫功能選單
    app.add_handler(CommandHandler(['start', 'menu', 'help', 'list'], start))
    app.add_handler(CallbackQueryHandler(button))
    # 中文關鍵字呼叫功能選單
    app.add_handler(MessageHandler(filters.TEXT & filters.Regex('^(目錄|說明|選單)$'), start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_stock_code))
    app.run_polling()

if __name__ == '__main__':
    main()
