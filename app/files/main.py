import logging
from telegram.ext import Application
from config import TELEGRAM_TOKEN
from handlers import setup_handlers

def main():
    """Запуск бота"""
    logging.basicConfig(
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        level=logging.INFO
    )
    logger = logging.getLogger(__name__)
    
    application = Application.builder().token(TELEGRAM_TOKEN).build()
    setup_handlers(application)
    
    logger.info("Бот запущен")
    application.run_polling()

if __name__ == "__main__":
    main()