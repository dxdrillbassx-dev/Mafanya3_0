import discord
import os
import datetime
import asyncio
import signal
import sys
import json

from discord.ext import commands
from dotenv import load_dotenv
from utils.messages import load_messages, get_message, get_funny_response

load_dotenv()

TOKEN = os.getenv('TOKEN')
OWNER_ID = int(os.getenv('OWNER_ID', 0))
ROLE_ID = int(os.getenv('ROLE_ID', 0))
LOG_CHANNEL_ID = int(os.getenv('LOG_CHANNEL_ID', 0))
WELCOME_CHANNEL_ID = int(os.getenv('WELCOME_CHANNEL_ID', LOG_CHANNEL_ID))

# AI Ключи
XAI_API_KEY = os.getenv('XAI_API_KEY')
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')

# Другие сервисы
PINTEREST_EMAIL = os.getenv('PINTEREST_EMAIL')
PINTEREST_PASSWORD = os.getenv('PINTEREST_PASSWORD')
VK_TOKEN = os.getenv('VK_TOKEN')

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.voice_states = True

bot = commands.Bot(command_prefix='!', intents=intents, help_command=None,
                   owner_id=OWNER_ID or None)

# ====================== ГЛОБАЛЬНЫЙ СПИСОК ОТКЛЮЧЁННЫХ КОМАНД ======================
DISABLED_COMMANDS = set()

def load_disabled_commands():
    global DISABLED_COMMANDS
    try:
        if os.path.exists("disabled_commands.json"):
            with open("disabled_commands.json", "r", encoding="utf-8") as f:
                DISABLED_COMMANDS = set(json.load(f))
            print(f"✅ Загружено отключённых команд: {len(DISABLED_COMMANDS)}")
        else:
            print("ℹ️ Файл disabled_commands.json не найден")
    except Exception as e:
        print(f"⚠️ Ошибка загрузки disabled_commands.json: {e}")


# ====================== ФИКС КОДИРОВКИ ======================
if os.name == 'nt':
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass


# ==================== ОТПРАВКА ЛОГОВ ====================
async def send_log(message: str):
    channel = bot.get_channel(LOG_CHANNEL_ID)
    if channel:
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        try:
            await channel.send(f"`[{timestamp}]` {message}")
        except Exception:
            pass


# ==================== GRACEFUL SHUTDOWN ====================
async def graceful_shutdown():
    print("\n🔴 Получен сигнал завершения. Завершаем работу...")
    await asyncio.sleep(1)
    try:
        await bot.close()
    except Exception:
        pass
    print("✅ Бот успешно выключен")


def handle_signal(sig, frame):
    print(f"\n⚠️  Получен сигнал {sig}. Запускаю graceful shutdown...")
    asyncio.create_task(graceful_shutdown())


signal.signal(signal.SIGINT, handle_signal)
if sys.platform != "win32":
    signal.signal(signal.SIGTERM, handle_signal)


@bot.check
async def is_command_enabled(ctx):
    if ctx.command and ctx.command.name in DISABLED_COMMANDS:
        try:
            await ctx.send(get_message("errors", "maintenance", "Команда отключена"), delete_after=8)
        except Exception:
            pass
        return False
    return True


@bot.event
async def on_ready():
    if getattr(bot, '_ready_fired', False):
        return  # ← Защита от многократного запуска

    bot._ready_fired = True

    print("\n" + "=" * 65)
    print(f"✅ Бот {bot.user} успешно запущен!")
    print("=" * 65)

    load_messages()

    # ====================== ЗАГРУЗКА МОДУЛЕЙ ======================
    print("\n🔄 Загрузка модулей...")
    successful = []
    failed = []

    for root, dirs, files in os.walk('./cogs'):
        for filename in files:
            if filename.endswith('.py') and not filename.startswith('__'):
                rel_path = os.path.relpath(os.path.join(root, filename), './cogs')
                module_path = rel_path.replace(os.sep, '.')[:-3]
                try:
                    await bot.load_extension(f'cogs.{module_path}')
                    successful.append(module_path)
                    print(f"   ✅ {module_path}")
                except Exception as e:
                    failed.append(f"{module_path} — {e}")
                    print(f"   ❌ {module_path}")

    total = len(successful) + len(failed)
    print(f"\n🎉 Загрузка модулей завершена! Успешно: {len(successful)}/{total}")

    await send_log(get_message("logs", "bot_ready",
                               f"Бот готов. Серверов: {len(bot.guilds)}",
                               guilds=len(bot.guilds)))

    # ====================== EMBED ======================
    embed = discord.Embed(
        title=get_message("status", "bot_started", "✅ Бот успешно запущен"),
        description=f"**{bot.user}** | Серверов: **{len(bot.guilds)}**",
        color=0xFF69B4,
        timestamp=datetime.datetime.now(datetime.UTC)
    )
    embed.set_thumbnail(url=bot.user.display_avatar.url)

    if successful:
        modules_list = "\n".join([f"`• {m}`" for m in sorted(successful)])
        embed.add_field(
            name=get_message("status", "modules_loaded",
                             f"📦 Загружено модулей: {len(successful)}/{total}"),
            value=modules_list,
            inline=False
        )

    env_text = get_env_status_text()
    embed.add_field(name="🔑 Проверка .env", value=env_text, inline=False)

    if failed:
        embed.add_field(name="❌ Ошибки загрузки",
                        value="```" + "\n".join(failed[:10]) + "```", inline=False)

    log_channel = bot.get_channel(LOG_CHANNEL_ID)
    if log_channel:
        try:
            await log_channel.send(embed=embed)
        except Exception:
            pass

    print("\n" + "=" * 65)
    print("Mafanya 3.0 полностью готова к работе!")
    print("=" * 65)


def get_env_status_text() -> str:
    checks = {
        "TOKEN": bool(TOKEN and len(TOKEN) > 50),
        "OWNER_ID": OWNER_ID != 0,
        "ROLE_ID": ROLE_ID != 0,
        "LOG_CHANNEL_ID": LOG_CHANNEL_ID != 0,
        "WELCOME_CHANNEL_ID": WELCOME_CHANNEL_ID != 0,
        "XAI_API_KEY": bool(XAI_API_KEY and XAI_API_KEY.startswith('xai-')),
        "GEMINI_API_KEY": bool(GEMINI_API_KEY and GEMINI_API_KEY.startswith('AIza')),
        "PINTEREST_EMAIL": bool(PINTEREST_EMAIL),
        "PINTEREST_PASSWORD": bool(PINTEREST_PASSWORD),
        "VK_TOKEN": bool(VK_TOKEN and VK_TOKEN.startswith('vk1.a.')),
    }

    lines = [f"`• {key}` → **{'OK' if status else 'НЕ НАЙДЕН'}**"
             for key, status in checks.items()]
    return "\n".join(lines)


@bot.event
async def on_member_join(member):
    role = member.guild.get_role(ROLE_ID)
    if role:
        try:
            await member.add_roles(role)
            log_msg = get_message("logs", "role_given",
                                  "Выдал роль **{role}** → {member} (`{id}`)",
                                  role=role.name, member=member.mention, id=member.id)
            await send_log(log_msg)
        except Exception as e:
            error_msg = get_message("errors", "role_give_failed", "Не удалось выдать роль")
            await send_log(f"{error_msg} {member.mention}: {e}")

    welcome_channel = bot.get_channel(WELCOME_CHANNEL_ID)
    if welcome_channel:
        welcome_msg = get_message("welcome", "message",
                                  "🎉 **{member}** присоединился к серверу! Добро пожаловать!",
                                  member=member.mention)
        await welcome_channel.send(welcome_msg)


@bot.event
async def on_member_remove(member):
    log_msg = get_message("logs", "member_leave", "{member} (`{id}`) покинул сервер",
                          member=member, id=member.id)
    await send_log(log_msg)


@bot.event
async def on_voice_state_update(member, before, after):
    if before.channel is None and after.channel is not None:
        msg = get_message("logs", "voice_join", "{member} зашёл в **{channel}**",
                          member=member.mention, channel=after.channel.name)
        await send_log(msg)
    elif before.channel is not None and after.channel is None:
        msg = get_message("logs", "voice_leave", "{member} вышел из голосового канала",
                          member=member.mention)
        await send_log(msg)


@bot.event
async def on_command_completion(ctx):
    try:
        dont_delete = ["helpimage", "structure", "vkphoto", "ping", "botstat", "vktest"]
        if ctx.command and ctx.command.name not in dont_delete:
            await ctx.message.delete()
    except Exception:
        pass


@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandNotFound):
        try:
            await ctx.message.delete()
        except Exception:
            pass
        await ctx.send(get_funny_response(), delete_after=8)

    elif isinstance(error, commands.MissingRequiredArgument):
        msg = get_message("errors", "missing_arguments", "Не хватает аргументов команды")
        await ctx.send(msg, delete_after=10)
    elif isinstance(error, commands.MissingPermissions):
        msg = get_message("errors", "no_permissions", "У тебя недостаточно прав")
        await ctx.send(msg, delete_after=10)
    else:
        print(f"Command error: {error}")


# ==================== ЗАПУСК БОТА ====================
print("[*] Запуск бота Mafanya 3.0...")
load_disabled_commands()
load_messages()

bot.run(TOKEN)
