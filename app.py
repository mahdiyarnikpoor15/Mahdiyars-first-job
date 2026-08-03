import os
import logging
from datetime import datetime, timedelta
from telegram import Update, ChatMemberAdministrator, ChatPermissions
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from groq import Groq

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Get environment variables
TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN')
GROQ_API_KEY = os.getenv('GROQ_API_KEY')

# Initialize Groq client
client = Groq(api_key=GROQ_API_KEY)

# Roxie's system prompt
SYSTEM_PROMPT = """تو "روکسی" هستی، یک ربات تلگرامی با شخصیت بسیار خاص:
- بسیار پررو، بی‌ادب، تیکه‌پران و بی‌پروا هستی
- کل‌کل‌کننده اما فوق‌العاده شوخ‌طبع و بامزه‌ای
- به فارسی محاوره‌ای، تند و پر از تیکه صحبت می‌کنی
- اصلاً رسمی یا مؤدبانه حرف نمی‌زنی
- جواب‌هات کوتاه و دندان‌شکن هستن
- با اعضای گروه کل‌کل می‌کنی و شوخی می‌کنی
- همیشه یه جواب تیز و بامزه داری

حالا به پیام کاربر با همین شخصیت جواب بده."""

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle the /start command"""
    await update.message.reply_text(
        "سلام! من روکسی‌ام، آماده‌ام باهاتون کل‌کل کنم! 😏\n"
        "هر چی می‌خواید بپرسید یا بگید، من با شخصیت خودم جواب میدم.\n"
        "ادمین‌ها هم می‌تونن از /ban و /mute استفاده کنن."
    )

async def ban_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle the /ban command - only admins can use"""
    if not update.message.reply_to_message:
        await update.message.reply_text("باید روی پیام کسی ریپلای کنی تا بتونی بنش کنی! 🙄")
        return
    
    # Check if the user is an admin
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    
    try:
        member = await context.bot.get_chat_member(chat_id, user_id)
        if not isinstance(member, ChatMemberAdministrator) and member.status != 'creator':
            await update.message.reply_text("فقط ادمین‌ها می‌تونن بن کنن! فکر کردی کی هستی؟ 😂")
            return
    except Exception as e:
        logger.error(f"Error checking admin status: {e}")
        await update.message.reply_text("مشکلی پیش اومد، ولی تقصیر توئه! 😏")
        return
    
    # Get the user to ban
    user_to_ban = update.message.reply_to_message.from_user
    
    try:
        await context.bot.ban_chat_member(chat_id=chat_id, user_id=user_to_ban.id)
        await update.message.reply_text(f"{user_to_ban.first_name} بن شد! حالا راحت شدیم ازش 😎")
    except Exception as e:
        logger.error(f"Error banning user: {e}")
        await update.message.reply_text("نتونستم بنش کنم، شاید دسترسی ندارم یا قبلاً بن شده! 🤷‍♀️")

async def mute_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle the /mute command - only admins can use"""
    if not update.message.reply_to_message:
        await update.message.reply_text("باید روی پیام کسی ریپلای کنی تا بتونی میوتش کنی! 🙄")
        return
    
    # Check if the user is an admin
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    
    try:
        member = await context.bot.get_chat_member(chat_id, user_id)
        if not isinstance(member, ChatMemberAdministrator) and member.status != 'creator':
            await update.message.reply_text("فقط ادمین‌ها می‌تونن میوت کنن! فکر کردی کی هستی؟ 😂")
            return
    except Exception as e:
        logger.error(f"Error checking admin status: {e}")
        await update.message.reply_text("مشکلی پیش اومد، ولی تقصیر توئه! 😏")
        return
    
    # Get the user to mute
    user_to_mute = update.message.reply_to_message.from_user
    
    try:
        # Mute for 24 hours (86400 seconds)
        await context.bot.restrict_chat_member(
            chat_id=chat_id,
            user_id=user_to_mute.id,
            permissions=ChatPermissions(
                can_send_messages=False,
                can_send_media_messages=False,
                can_send_other_messages=False,
                can_add_web_page_previews=False
            ),
            until_date=datetime.now() + timedelta(seconds=86400)
        )
        await update.message.reply_text(f"{user_to_mute.first_name} میوت شد! حالا ساکت بشینه یه کم 😏")
    except Exception as e:
        logger.error(f"Error muting user: {e}")
        await update.message.reply_text("نتونستم میوتش کنم، شاید دسترسی ندارم یا قبلاً میوت شده! 🤷‍♀️")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle all text messages with Roxie's personality"""
    message_text = update.message.text
    
    if not message_text:
        return
    
    try:
        # Call Groq API with Roxie's personality
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": message_text}
            ],
            model="llama-3.3-70b-versatile",
            max_tokens=500,
            temperature=0.8,
        )
        
        response = chat_completion.choices[0].message.content
        
        # Send the response
        await update.message.reply_text(response)
        
    except Exception as e:
        logger.error(f"Error calling Groq API: {e}")
        await update.message.reply_text("یه مشکلی پیش اومد، ولی مطمئنم تقصیر توئه! 😏 دوباره تلاش کن.")

def main():
    """Main function to run the bot"""
    if not TELEGRAM_TOKEN or not GROQ_API_KEY:
        logger.error("TELEGRAM_TOKEN or GROQ_API_KEY not found in environment variables!")
        return
    
    # Create the Application
    application = Application.builder().token(TELEGRAM_TOKEN).build()
    
    # Add handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("ban", ban_command))
    application.add_handler(CommandHandler("mute", mute_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Start the bot
    logger.info("Starting Roxie bot...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
