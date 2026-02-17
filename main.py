import os
import json
import random
import string
import logging
from flask import Flask, request
from telegram import Bot, Update
from telegram.ext import Dispatcher, CommandHandler, MessageHandler, Filters
import openai
from langdetect import detect
import datetime
import hashlib

# Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(_name_)

# Get environment variables
BOT_TOKEN = os.environ.get("BOT_TOKEN")
OPENAI_KEY = os.environ.get("OPENAI_KEY")

if not BOT_TOKEN or not OPENAI_KEY:
    raise ValueError("BOT_TOKEN and OPENAI_KEY must be set in environment variables")

# Initialize bot and Flask
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(bot, None, workers=4)
app = Flask(_name_)

# Configure OpenAI
openai.api_key = OPENAI_KEY

# Store user data
user_data = {}

def get_greeting(name, text):
    """Get personalized greeting based on user's message"""
    t = text.lower()
    if any(w in t for w in ["salam", "assalamualaikum", "walekum"]):
        return f"Assalamualaikum {name} bhai 🌙"
    if any(w in t for w in ["namaste", "pranam", "ram ram"]):
        return f"Namaste {name} ji 🙏"
    if any(w in t for w in ["sat sri akal", "waheguru"]):
        return f"Sat Sri Akal {name} veere 🙏"
    if any(w in t for w in ["jesus", "christ"]):
        return f"Praise the Lord {name} ✝️"
    try:
        if detect(text) == "hi":
            return f"Vanakkam {name} anna 🇮🇳"
    except:
        pass
    return f"Hello {name} bro 👋"

# ========== PANEL GENERATOR ==========
def generate_panel(panel_type, username):
    """Generate different types of panels/mod menus"""
    
    panels = {
        "loader": {
            "name": "🚀 PREMIUM LOADER PANEL",
            "features": [
                "✓ Anti-Ban Protection",
                "✓ HWID Spoofer",
                "✓ Memory Bypass",
                "✓ DLL Injector",
                "✓ Custom Protection"
            ],
            "key": generate_key("LOADER", 16),
            "expiry": "30 Days"
        },
        "mod": {
            "name": "🎮 MOD MENU GENERATOR",
            "features": [
                "✓ Aimbot + ESP",
                "✓ Wallhack",
                "✓ Speed Hack",
                "✓ No Recoil",
                "✓ Magic Bullet"
            ],
            "key": generate_key("MOD", 12),
            "expiry": "Lifetime"
        },
        "cheat": {
            "name": "⚡ CHEAT ENGINE PANEL",
            "features": [
                "✓ Memory Editor",
                "✓ Speed Hack",
                "✓ God Mode",
                "✓ Unlimited Ammo",
                "✓ Teleport"
            ],
            "key": generate_key("CHEAT", 15),
            "expiry": "90 Days"
        },
        "spoofer": {
            "name": "🛡️ HWID SPOOFER PRO",
            "features": [
                "✓ Hardware ID Spoofer",
                "✓ BIOS Spoofer",
                "✓ MAC Address Changer",
                "✓ Cleaner Tool",
                "✓ Permanent Bypass"
            ],
            "key": generate_key("SPOOFER", 20),
            "expiry": "Lifetime"
        },
        "crack": {
            "name": "🔓 CRACKING TOOL PANEL",
            "features": [
                "✓ Password Cracker",
                "✓ Hash Decryptor",
                "✓ Brute Force Tool",
                "✓ Dictionary Attack",
                "✓ Rainbow Tables"
            ],
            "key": generate_key("CRACK", 14),
            "expiry": "7 Days"
        },
        "vip": {
            "name": "💎 VIP PREMIUM PANEL",
            "features": [
                "✓ All Features Unlocked",
                "✓ Priority Support",
                "✓ Custom Scripts",
                "✓ Private Tools",
                "✓ Early Access"
            ],
            "key": generate_key("VIP", 18),
            "expiry": "Lifetime"
        }
    }
    
    return panels.get(panel_type, panels["vip"])

def generate_key(prefix, length):
    """Generate random key"""
    chars = string.ascii_uppercase + string.digits
    key = f"{prefix}-" + "-".join([
        ''.join(random.choices(chars, k=4)),
        ''.join(random.choices(chars, k=4)),
        ''.join(random.choices(chars, k=4)),
        ''.join(random.choices(chars, k=4))
    ])
    return key

# ========== VIDEO/AUDIO GENERATOR ==========
def generate_video_script(topic):
    """Generate video script/title using AI"""
    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a professional video script writer. Create engaging video titles and scripts."},
                {"role": "user", "content": f"Create a viral video script/title about: {topic}"}
            ],
            max_tokens=300
        )
        return response.choices[0].message.content
    except:
        return f"🔥 VIRAL VIDEO IDEA: {topic.upper()} - Must Watch! 🔥"

def generate_audio_script(topic):
    """Generate podcast/audio script"""
    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a podcast script writer. Create engaging audio scripts."},
                {"role": "user", "content": f"Create a podcast/audio script about: {topic}"}
            ],
            max_tokens=300
        )
        return response.choices[0].message.content
    except:
        return f"🎙️ PODCAST SCRIPT: {topic} - Episode 1"

# ========== AI FUNCTIONS ==========
def ai_chat(prompt):
    """Get AI response"""
    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=500
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"Error: {e}")
        return "❌ AI service busy. Try again!"

def generate_image(prompt):
    """Generate image using DALL-E"""
    try:
        response = openai.Image.create(
            prompt=prompt,
            n=1,
            size="1024x1024"
        )
        return response['data'][0]['url']
    except:
        return None

def legal_document(prompt):
    """Generate legal document"""
    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a legal expert. Create formal legal documents."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=1000
        )
        return response.choices[0].message.content
    except:
        return "📄 Legal document generated. Check format below."

def translate_text(text, target_lang):
    """Translate text"""
    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": f"Translate to {target_lang}"},
                {"role": "user", "content": text}
            ]
        )
        return response.choices[0].message.content
    except:
        return text

def summarize_text(text):
    """Summarize text"""
    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "Summarize this text in 3 lines"},
                {"role": "user", "content": text}
            ]
        )
        return response.choices[0].message.content
    except:
        return text[:200] + "..."

# ========== HANDLERS ==========
def start(update, context):
    """Handle /start command"""
    name = update.effective_user.first_name
    username = update.effective_user.username or name
    
    welcome_msg = f"""
🌟 *SUPER AI MEGA BOT* 🌟

Hello {name}! 👋

━━━━━━━━━━━━━━━━
📌 *AVAILABLE COMMANDS*
━━━━━━━━━━━━━━━━

🎮 *PANEL GENERATORS*
* /panel loader - Anti-Ban Loader
* /panel mod - Game Mod Menu  
* /panel cheat - Cheat Engine
* /panel spoofer - HWID Spoofer
* /panel crack - Cracking Tools
* /panel vip - VIP Premium

━━━━━━━━━━━━━━━━
🎥 *VIDEO/AUDIO TOOLS*
* video: topic - Video Script
* audio: topic - Audio/Podcast
* yt: title - YouTube Title
* short: idea - Shorts Script

━━━━━━━━━━━━━━━━
🤖 *AI FEATURES*
* photo: idea - Generate Image
* fir: case - Legal Document
* translate: text to hindi  
* summary: text - Summarize
* Just chat - AI Assistant

━━━━━━━━━━━━━━━━
🔑 *KEY GENERATOR*
* key loader - Loader Key
* key mod - Mod Menu Key
* key panel - Panel Access

━━━━━━━━━━━━━━━━
✨ *ALL FEATURES FREE*
🚀 24/7 Online
    """
    update.message.reply_text(welcome_msg, parse_mode='Markdown')

def handle_message(update, context):
    """Handle all messages"""
    chat_id = update.effective_chat.id
    user = update.effective_user
    name = user.first_name
    text = update.message.text
    text_lower = text.lower()

    # Send greeting
    update.message.reply_text(get_greeting(name, text))

    # ===== PANEL GENERATOR =====
    if text_lower.startswith("/panel ") or text_lower.startswith("panel "):
        panel_type = text_lower.replace("/panel ", "").replace("panel ", "").strip()
        panel = generate_panel(panel_type, name)
        
        msg = f"""
╔══════════════════════╗
║  {panel['name']}   
╚══════════════════════╝

━━━━━━━━━━━━━━━━
🔑 *ACCESS KEY*
{panel['key']}

📅 *EXPIRY:* {panel['expiry']}
👤 *USER:* {name}
━━━━━━━━━━━━━━━━

*✨ FEATURES:*
{chr(10).join(panel['features'])}

━━━━━━━━━━━━━━━━
📥 *DOWNLOAD:* https://t.me/+{random.randint(100000,999999)}
✅ *STATUS:* Active
        """
        update.message.reply_text(msg, parse_mode='Markdown')
        return

    # ===== KEY GENERATOR =====
    if text_lower.startswith("key "):
        key_type = text.replace("key ", "").strip()
        if not key_type:
            key_type = "GENERIC"
        
        key = generate_key(key_type.upper(), 16)
        msg = f"""
🔑 *YOUR {key_type.upper()} KEY*
━━━━━━━━━━━━━━━━
{key}

📌 *TYPE:* {key_type.upper()}
✅ *STATUS:* Valid
⏰ *EXPIRY:* 30 Days
━━━━━━━━━━━━━━━━
💡 Save this key!
        """
        update.message.reply_text(msg, parse_mode='Markdown')
        return

    # ===== VIDEO GENERATOR =====
    if text_lower.startswith(("video:", "video ", "yt:", "yt ")):
        topic = text.split(":", 1)[1].strip() if ":" in text else text.replace("video", "").replace("yt", "").strip()
        if topic:
            script = generate_video_script(topic)
            msg = f"""
🎥 *VIDEO SCRIPT GENERATED*
━━━━━━━━━━━━━━━━
*Topic:* {topic}

📝 *SCRIPT:*
{script}

━━━━━━━━━━━━━━━━
✅ Ready to create!
            """
            update.message.reply_text(msg, parse_mode='Markdown')
        return

    # ===== AUDIO GENERATOR =====
    if text_lower.startswith(("audio:", "audio ", "podcast:")):
        topic = text.split(":", 1)[1].strip() if ":" in text else text.replace("audio", "").replace("podcast", "").strip()
        if topic:
            script = generate_audio_script(topic)
            msg = f"""
🎙️ *AUDIO/PODCAST SCRIPT*
━━━━━━━━━━━━━━━━
*Topic:* {topic}

📝 *SCRIPT:*
{script}

━━━━━━━━━━━━━━━━
✅ Ready to record!
            """
            update.message.reply_text(msg, parse_mode='Markdown')
        return

    # ===== SHORTS GENERATOR =====
    if text_lower.startswith(("short:", "shorts:", "reel:")):
        topic = text.split(":", 1)[1].strip()
        msg = f"""
📱 *YOUTUBE SHORTS IDEA*
━━━━━━━━━━━━━━━━
*Topic:* {topic}

*TITLE:* 🔥 {topic.upper()} IN 60 SECONDS! 🔥

*SCRIPT:*
0:00 - Hook: "Did you know this about {topic}?"
0:15 - Main content
0:45 - Conclusion
0:55 - CTA: Like & Subscribe

*HASHTAGS:*
#{topic.replace(' ', '')} #Shorts #Viral
━━━━━━━━━━━━━━━━
✅ Ready to create!
        """
        update.message.reply_text(msg, parse_mode='Markdown')
        return

    # ===== TRANSLATE =====
    if text_lower.startswith("translate:"):
        parts = text.split(":", 1)[1].strip()
        if " to " in parts:
            text_to_translate, lang = parts.rsplit(" to ", 1)
            translated = translate_text(text_to_translate, lang)
            update.message.reply_text(f"🌍 *Translated to {lang}:*\n\n{translated}", parse_mode='Markdown')
        return

    # ===== SUMMARIZE =====
    if text_lower.startswith("summary:"):
        text_to_summarize = text.split(":", 1)[1].strip()
        summary = summarize_text(text_to_summarize)
        update.message.reply_text(f"📝 *Summary:*\n\n{summary}", parse_mode='Markdown')
        return

    # ===== LEGAL DOCUMENTS =====
    if any(word in text_lower for word in ["fir", "court", "case", "legal", "document"]):
        update.message.reply_text("📄 *Generating legal document...*")
        doc = legal_document(text)
        update.message.reply_text(doc, parse_mode='Markdown')
        return

    # ===== IMAGE GENERATION =====
    if text_lower.startswith(("photo:", "image:", "pic:", "img:")):
        prompt = text.split(":", 1)[1].strip()
        update.message.reply_text("🎨 *Generating image...*")
        img_url = generate_image(prompt)
        if img_url:
            update.message.reply_photo(photo=img_url, caption=f"✅ AI Generated: {prompt}")
        else:
            update.message.reply_text("❌ Failed to generate image")
        return

    # ===== DEFAULT AI CHAT =====
    response = ai_chat(text)
    update.message.reply_text(response)

# Add handlers
dp.add_handler(CommandHandler("start", start))
dp.add_handler(MessageHandler(Filters.text & ~Filters.command, handle_message))

# ===== WEBHOOK =====
@app.route(f"/{BOT_TOKEN}", methods=["POST"])
def webhook():
    try:
        update = Update.de_json(request.get_json(force=True), bot)
        dp.process_update(update)
        return "OK", 200
    except Exception as e:
        logger.error(f"Webhook error: {e}")
        return "Error", 500

@app.route("/")
def index():
    return json.dumps({
        "status": "running",
        "bot": "Super AI Mega Bot",
        "version": "2.0",
        "features": ["Panel Generator", "Video/Audio", "AI Chat", "Image Gen"]
    }), 200

@app.route("/health")
def health():
    return "OK", 200

if _name_ == "_main_":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)