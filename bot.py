import asyncio
import json
import os
import re
from datetime import datetime, timedelta, timezone
from aiogram import Bot, Dispatcher, F, Router
from aiogram.types import (
    Message, CallbackQuery, FSInputFile, ChatPermissions, ChatMemberUpdated,
    ReplyKeyboardMarkup, KeyboardButton,
    InlineKeyboardMarkup, InlineKeyboardButton
)
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

# ================= SOZLAMALAR =================
BOT_TOKEN = "9131181275:AAFA6Hri8N-UOag9iB0fuDe2-KHg7y4q8uc"
ADMIN_ID = 8372285180
DB_FILE = "bot_data.json"
GIF_FILE = "almaz_tushdi.gif"

CATEGORIES = {
    "oddiy": "💎 Oddiy olmoslar",
    "levelup": "🆙 Level Up olmoslar",
    "vaucher": "🎟 Vaucherlar",
    "arzon": "🔥 Arzon olmoslar"
}

DEFAULT_BAD_WORDS = [
    # 18+ va adult so'zlar
    "sex", "seks", "porno", "porn", "xnxx", "xvideos", "brazzers", "intim",
    "erotika", "erotik", "seksual", "sexual", "nudes", "nud", "minet",
    # Oila a'zolarga qaratilgan haqoratlar
    "onangni", "oneni", "onang", "oneng", "onangdi", "onendi",
    "otangni", "oteni", "otang", "oteng", "otangdi", "otendi",
    "opangni", "openi", "opang", "openg", "opangdi", "opendi",
    "singlingni", "singlini", "singling", "singlingdi",
    "xotiningni", "xotinini", "buvingni", "buvini", "avlodingni",
    # O'zbekcha so'kinish va haqoratlar
    "jalab", "jalap", "qanjiq", "qanjq", "sikay", "sikey", "sikaman", "sik",
    "sikish", "siktir", "siktirib", "kot", "ko't", "kotvacha", "ko'tvachcha",
    "qo'toq", "qotoq", "qotaq", "am", "aminga", "aming", "amcha", "amlar",
    "gandon", "gando'n", "pidaraz", "pidaras", "pidar", "dalbayob", "dalbayop",
    "haromi", "xaromi", "haromzoda", "xaromzoda", "bachchag'ar", "bachchagar",
    "itdan tarqagan", "itvachcha", "sharmanda", "foxisha", "fohisha", "buzuq",
    "lo'x", "lox", "chmo", "terpila", "kazzob", "iflos", "maraz", "hayvon",
    "eshshak", "eshak", "cho'chqa", "chochqa", "to'ng'iz", "tongiz", "lanati",
    "la'nati", "yiban", "eblan", "yban", "debil", "dibil", "daun", "psix",
    # Ruscha so'kinishlar
    "suka", "cyka", "blyat", "blyad", "blya", "nahuy", "naxuy", "xuy", "huy",
    "xuynya", "huynya", "pizdes", "pizdets", "pizda", "yob", "yobtvoymat",
    "ebat", "yebat", "mudak", "svoloch", "tvar", "ublyudok", "shlyuxa", "shluxa"
]

XXX_REGEX = re.compile(r"[xх]{3,}", re.IGNORECASE)

AD_REGEX = re.compile(
    r"(https?://|www\.|t\.me/|telegram\.me/|@[a-zA-Z0-9_]{4,}|\b[a-zA-Z0-9-]+\.(uz|ru|com|net|org|io|me|xyz|top|gg)\b)",
    re.IGNORECASE
)
# ==============================================

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
router = Router()

def is_free_price(price_text: str) -> bool:
    clean = (price_text or "").strip().lower()
    if any(word in clean for word in ["tekin", "free", "bepul"]):
        return True
    digits = re.sub(r"[^0-9]", "", clean)
    if digits != "" and int(digits) == 0:
        return True
    return False

def load_data():
    default_help = (
        "ℹ️ <b>F2 bekuz ff (@bekuzff) — Botdan foydalanish tartibi:</b>\n\n"
        "1️⃣ <b>«🛒 Buyurtma berish»</b> tugmasini bosing va kerakli bo'limni tanlang.\n"
        "2️⃣ O'zingizga ma'qul olmos paketini yoki vaucherni tanlang.\n"
        "3️⃣ Free Fire o'yin <b>ID raqamingizni</b> (kamida 8 ta son) hamda bog'lanish uchun <b>Telegram username</b>'ingizni kiriting.\n"
        "4️⃣ Ko'rsatilgan karta raqamiga to'lovni amalga oshiring va <b>to'lov cheki rasmini (skrinshotini)</b> botga yuboring.\n"
        "🆓 <i>Agar paket narxi «Tekin / Free» bo'lsa, to'lov va chek talab qilinmaydi!</i>\n\n"
        "🛡 <b>Bepul Guruh Himoyasi (Moderator):</b>\n"
        "Majburiy obunani tasdiqlang va <b>«🛡 Mening guruhlarim»</b> tugmasi orqali botni o'z guruhingizga <b>Admin</b> qilib qo'shing — bot guruhingizdagi haqoratli so'zlarni (<code>xxx</code>, <code>sex</code> va b.) va reklamalarni avtomatik o'chirib, qoidabuzarlarni vaqtinchalik bloklaydi!\n\n"
        "📺 YouTube kanalimiz: @bekuzff"
    )
    if not os.path.exists(DB_FILE):
        data = {
            "card": "4916 9903 6956 8545 X.X uzum karta",
            "packages": [
                {"id": 1, "category": "levelup", "name": "120 almaz 6lvl package", "price": "5000 so'm"}
            ],
            "gifts": [],
            "orders": [],
            "users": [],
            "report_group": None,
            "help_text": default_help,
            "gif_file_id": None,
            "force_sub": {
                "enabled": True,
                "youtube": [
                    {"id": 1, "name": "F2 bekuz ff (@bekuzff)", "url": "https://www.youtube.com/@bekuzff?sub_confirmation=1"}
                ],
                "telegram": []
            },
            "yt_confirmed_users": [],
            "group_guard": {
                "enabled": True,
                "anti_swear": True,
                "anti_ads": True,
                "mute_minutes": 10,
                "bad_words": DEFAULT_BAD_WORDS.copy()
            },
            "managed_groups": {}
        }
        save_data(data)
        return data

    with open(DB_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    data.setdefault("users", [])
    data.setdefault("gifts", [])
    data.setdefault("help_text", default_help)
    data.setdefault("yt_confirmed_users", data.get("yt_subscribed", []))
    data.setdefault("managed_groups", {})
    data.setdefault("force_sub", {
        "enabled": True,
        "youtube": [
            {"id": 1, "name": "F2 bekuz ff (@bekuzff)", "url": "https://www.youtube.com/@bekuzff?sub_confirmation=1"}
        ],
        "telegram": []
    })
    data["force_sub"].setdefault("enabled", True)
    data["force_sub"].setdefault("youtube", [])
    data["force_sub"].setdefault("telegram", [])

    data.setdefault("group_guard", {
        "enabled": True,
        "anti_swear": True,
        "anti_ads": True,
        "mute_minutes": 10,
        "bad_words": DEFAULT_BAD_WORDS.copy()
    })
    data["group_guard"].setdefault("mute_minutes", 10)
    existing_bw = data["group_guard"].setdefault("bad_words", [])
    for w in DEFAULT_BAD_WORDS:
        if w not in existing_bw:
            existing_bw.append(w)

    for p in data.get("packages", []):
        p.setdefault("category", "oddiy")
    return data

def save_data(data):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def register_user(user_id: int):
    data = load_data()
    if user_id not in data["users"]:
        data["users"].append(user_id)
        save_data(data)

def normalize_username(text: str) -> str:
    clean = text.strip()
    if "t.me/" in clean:
        clean = clean.split("t.me/")[-1].split("/")[0].split("?")[0]
    if not clean.startswith("@"):
        clean = "@" + clean
    return clean

# ================= QAT'IY MAJBURIY OBUNA TEKSHIRUVI =================
async def get_missing_subscriptions(user_id: int):
    if user_id == ADMIN_ID:
        return [], []
    data = load_data()
    fsub = data.get("force_sub", {})
    if not fsub.get("enabled", True):
        return [], []

    missing_tg = []
    for ch in fsub.get("telegram", []):
        uname = ch["username"]
        try:
            member = await bot.get_chat_member(uname, user_id)
            if member.status in ["left", "kicked"]:
                missing_tg.append(ch)
        except Exception:
            missing_tg.append(ch)

    missing_yt = []
    yt_list = fsub.get("youtube", [])
    if yt_list and user_id not in data.get("yt_confirmed_users", []):
        missing_yt = yt_list

    return missing_tg, missing_yt

async def is_user_fully_subscribed(user_id: int) -> bool:
    missing_tg, missing_yt = await get_missing_subscriptions(user_id)
    return not missing_tg and not missing_yt

def build_sub_keyboard(missing_tg, missing_yt):
    buttons = []
    for ch in missing_tg:
        url = f"https://t.me/{ch['username'].lstrip('@')}"
        buttons.append([InlineKeyboardButton(text=f"📢 {ch['name']} ({ch['username']})", url=url)])
    for yt in missing_yt:
        buttons.append([InlineKeyboardButton(text=f"📺 {yt['name']}", url=yt["url"])])
    buttons.append([InlineKeyboardButton(text="✅ Obuna bo'ldim / Tekshirish", callback_data="check_all_subs")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

async def ensure_subscribed(target: Message | CallbackQuery) -> bool:
    user_id = target.from_user.id
    missing_tg, missing_yt = await get_missing_subscriptions(user_id)
    if not missing_tg and not missing_yt:
        return True

    text = (
        "🔒 <b>Botdan va Guruh Himoyasidan foydalanish uchun majburiy obuna!</b>\n\n"
        "Barcha imkoniyatlardan foydalanish uchun quyidagi kanal va sahifalarga obuna bo'ling:\n"
        "<i>(Obuna bo'lgach, pastdagi «✅ Obuna bo'ldim / Tekshirish» tugmasini bosing)</i>"
    )
    kb = build_sub_keyboard(missing_tg, missing_yt)
    if isinstance(target, CallbackQuery):
        await target.answer("❗️ Avval barcha kanallarga obuna bo'ling!", show_alert=True)
        await target.message.answer(text, parse_mode="HTML", reply_markup=kb)
    else:
        await target.answer(text, parse_mode="HTML", reply_markup=kb)
    return False

@router.callback_query(F.data == "check_all_subs")
async def callback_check_subs(call: CallbackQuery):
    uid = call.from_user.id
    data = load_data()
    if uid not in data["yt_confirmed_users"]:
        data["yt_confirmed_users"].append(uid)
        save_data(data)

    missing_tg, missing_yt = await get_missing_subscriptions(uid)
    if missing_tg or missing_yt:
        await call.answer("❌ Hali barcha Telegram kanallarga obuna bo'lmadingiz!", show_alert=True)
        try:
            await call.message.edit_reply_markup(reply_markup=build_sub_keyboard(missing_tg, missing_yt))
        except Exception:
            pass
        return

    try:
        await call.message.delete()
    except Exception:
        pass

    data = load_data()
    activated_groups = []
    for gid_str, info in data.get("managed_groups", {}).items():
        if info.get("owner_id") == uid and not info.get("activated_notified"):
            try:
                await bot.send_message(
                    int(gid_str),
                    "✅ <b>Guruh egasi majburiy obunani tasdiqladi!</b>\n"
                    "🛡 Ushbu guruhda haqoratli so'zlar (<code>xxx</code>, <code>sex</code> va b.) hamda reklama/havolalar himoyasi avtomatik ishga tushdi!\n"
                    "<i>Sozlamalar uchun guruhda <code>/guard</code> yozing.</i>",
                    parse_mode="HTML"
                )
                info["activated_notified"] = True
                activated_groups.append(info.get("title", "Guruh"))
            except Exception:
                pass
    if activated_groups:
        save_data(data)

    extra_txt = ""
    if activated_groups:
        extra_txt = f"\n\n🛡 Quyidagi guruhlaringizda himoya avtomatik yoqildi: <b>{', '.join(activated_groups)}</b>"

    await call.message.answer(
        "🎉 <b>Obuna muvaffaqiyatli tasdiqlandi!</b>\n"
        "Endi botning barcha bo'limlaridan hamda <b>🛡 Mening guruhlarim</b> (guruh himoyasi) funksiyasidan to'liq foydalanishingiz mumkin:" + extra_txt,
        parse_mode="HTML",
        reply_markup=main_menu(uid)
    )
    await call.answer("✅ Tasdiqlandi!")

# ================= GIF YUBORISH =================
async def send_done_with_gif(chat_id: int | str, caption: str):
    data = load_data()
    gif_id = data.get("gif_file_id")
    try:
        if gif_id:
            await bot.send_animation(chat_id, animation=gif_id, caption=caption, parse_mode="HTML")
            return
        elif os.path.exists(GIF_FILE):
            sent = await bot.send_animation(chat_id, animation=FSInputFile(GIF_FILE), caption=caption, parse_mode="HTML")
            if sent.animation:
                data["gif_file_id"] = sent.animation.file_id
                save_data(data)
            return
    except Exception as e:
        print(f"GIF yuborishda xatolik: {e}")
    await bot.send_message(chat_id, caption, parse_mode="HTML")

# ================= HOLATLAR (FSM) =================
class OrderState(StatesGroup):
    waiting_ff_id = State()
    waiting_username = State()
    waiting_receipt = State()

class SupportState(StatesGroup):
    waiting_message = State()

class AdminState(StatesGroup):
    waiting_card = State()
    waiting_pkg_cat = State()
    waiting_pkg_name = State()
    waiting_pkg_price = State()
    waiting_edit_price = State()
    waiting_edit_name = State()
    waiting_group_username = State()
    waiting_broadcast = State()
    waiting_help_text = State()
    waiting_gif = State()
    waiting_gift_media = State()
    waiting_gift_name = State()
    waiting_gift_price = State()
    waiting_sub_tg_uname = State()
    waiting_sub_tg_name = State()
    waiting_sub_yt_url = State()
    waiting_sub_yt_name = State()
    waiting_bad_word = State()
    waiting_mute_minutes = State()

def main_menu(user_id: int):
    buttons = [
        [KeyboardButton(text="💎 Olmos narxlari"), KeyboardButton(text="🛒 Buyurtma berish")],
        [KeyboardButton(text="🎁 Giftlar kolleksiyasi"), KeyboardButton(text="🛡 Mening guruhlarim")],
        [KeyboardButton(text="📺 YouTube: @bekuzff"), KeyboardButton(text="✍️ Adminga yozish")],
        [KeyboardButton(text="ℹ️ Yordam")]
    ]
    if user_id == ADMIN_ID:
        buttons.append([KeyboardButton(text="👑 Admin Panel")])
    return ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)

def categories_kb(prefix: str):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=title, callback_data=f"{prefix}_{key}")]
        for key, title in CATEGORIES.items()
    ])

# ================= BOT GURUHGA QO'SHILGANDA / ADMIN QILINGANDA =================
@router.my_chat_member()
async def on_bot_chat_member_update(event: ChatMemberUpdated):
    if event.chat.type not in ["group", "supergroup"]:
        return

    new_status = event.new_chat_member.status
    adder = event.from_user
    chat_id_str = str(event.chat.id)
    data = load_data()

    if new_status in ["administrator", "member"]:
        existing = data["managed_groups"].get(chat_id_str, {})
        owner_id = adder.id if adder else existing.get("owner_id", ADMIN_ID)
        subscribed = await is_user_fully_subscribed(owner_id)

        data["managed_groups"][chat_id_str] = {
            "title": event.chat.title or "Guruh",
            "owner_id": owner_id,
            "anti_swear": existing.get("anti_swear", True),
            "anti_ads": existing.get("anti_ads", True),
            "mute_minutes": existing.get("mute_minutes", data.get("group_guard", {}).get("mute_minutes", 10)),
            "activated_notified": subscribed and new_status == "administrator"
        }
        save_data(data)

        if new_status == "administrator":
            me = await bot.get_me()
            if subscribed:
                await bot.send_message(
                    event.chat.id,
                    f"🛡 <b>Guruh himoyasi faollashtirildi!</b>\n\n"
                    f"✅ Bot ushbu guruhda haqoratli/so'kinish so'zlarini (<code>xxx</code>, <code>sex</code> va b.) "
                    f"hamda reklama/havolalarni avtomatik o'chiradi va qoidabuzarlarni vaqtinchalik bloklaydi.\n\n"
                    f"⚙️ Sozlamalarni o'zgartirish uchun guruhda <code>/guard</code> buyrug'ini yozing.",
                    parse_mode="HTML"
                )
            else:
                kb = InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="🔓 Botga kirib obunani tasdiqlash", url=f"https://t.me/{me.username}?start=guard")]
                ])
                await bot.send_message(
                    event.chat.id,
                    "⚠️ <b>Guruh himoyasi hozircha bloklangan!</b>\n\n"
                    "Botni guruhga qo'shgan admin hali majburiy obuna kanallariga obuna bo'lib tasdiqlamagan.\n"
                    "Pastdagi tugma orqali botga kirib kanallarga obuna bo'ling va <b>«✅ Obuna bo'ldim / Tekshirish»</b> tugmasini bosing — shundan so'ng himoya avtomatik ishga tushadi!",
                    parse_mode="HTML",
                    reply_markup=kb
                )
        elif new_status == "member":
            await bot.send_message(
                event.chat.id,
                "👋 Salom! Guruhda haqoratli so'zlar va reklamalarni o'chirishim hamda qoidabuzarlarni bloklashim uchun meni guruhga <b>Admin</b> qiling (<i>Xabarlarni o'chirish</i> va <i>Foydalanuvchilarni cheklash</i> huquqlari bilan).",
                parse_mode="HTML"
            )
    elif new_status in ["left", "kicked"]:
        if chat_id_str in data["managed_groups"]:
            del data["managed_groups"][chat_id_str]
            save_data(data)

# ================= FOYDALANUVCHI UCHUN "🛡 MENING GURUHLARIM" =================
@router.message(F.text == "🛡 Mening guruhlarim", F.chat.type == "private")
async def user_my_groups(message: Message):
    if not await ensure_subscribed(message):
        return
    uid = message.from_user.id
    data = load_data()
    me = await bot.get_me()
    add_url = f"https://t.me/{me.username}?startgroup=true&admin=delete_messages+restrict_members"

    my_grps = [
        (gid, info) for gid, info in data.get("managed_groups", {}).items()
        if info.get("owner_id") == uid or uid == ADMIN_ID
    ]

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Botni guruhga Admin qilib qo'shish", url=add_url)]
    ])

    if not my_grps:
        await message.answer(
            "🛡 <b>Bepul Guruh Himoyasi (Moderator)</b>\n\n"
            "Siz majburiy obunani tasdiqlagansiz! Endi pastdagi tugma orqali botni o'zingizning guruhingizga <b>Admin</b> qilib qo'shishingiz mumkin:\n\n"
            "✅ Haqoratli va so'kinish so'zlarini (<code>xxx</code>, <code>sex</code>, <code>onangni</code> va 130+ so'z) avtomatik o'chiradi\n"
            "✅ Reklama, havola, @username va forward xabarlarni o'chiradi\n"
            "✅ Qoidabuzarlarni vaqtinchalik bloklaydi (mute)\n\n"
            "<i>Guruh ichida <code>/guard</code> buyrug'ini yozib sozlamalarni boshqarishingiz mumkin.</i>",
            parse_mode="HTML",
            reply_markup=kb
        )
        return

    lines = ["🛡 <b>Sizning ulangan guruhlaringiz:</b>\n"]
    for gid, info in my_grps:
        s_st = "✅" if info.get("anti_swear", True) else "❌"
        a_st = "✅" if info.get("anti_ads", True) else "❌"
        lines.append(
            f"📌 <b>{info.get('title', 'Guruh')}</b>\n"
            f"   So'kinish/XXX: {s_st} | Reklama: {a_st} | Mute: {info.get('mute_minutes', 10)} daq"
        )
    lines.append("\n<i>Sozlamalarni o'zgartirish uchun o'sha guruh ichida <code>/guard</code> deb yozing.</i>")
    await message.answer("\n".join(lines), parse_mode="HTML", reply_markup=kb)

# ================= GURUH ICHIDA /guard SOZLAMALAR MENYUSI =================
def build_group_guard_kb(chat_id: str, grp_cfg: dict):
    s_txt = "✅ So'kinish & XXX: YOQILGAN" if grp_cfg.get("anti_swear", True) else "❌ So'kinish & XXX: O'CHIRILGAN"
    a_txt = "✅ Reklama filtri: YOQILGAN" if grp_cfg.get("anti_ads", True) else "❌ Reklama filtri: O'CHIRILGAN"
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=s_txt, callback_data=f"gg_sw_{chat_id}")],
        [InlineKeyboardButton(text=a_txt, callback_data=f"gg_ad_{chat_id}")],
        [
            InlineKeyboardButton(text="⏳ Mute: 5m", callback_data=f"gg_mt_{chat_id}_5"),
            InlineKeyboardButton(text="⏳ Mute: 15m", callback_data=f"gg_mt_{chat_id}_15"),
            InlineKeyboardButton(text="⏳ Mute: 60m", callback_data=f"gg_mt_{chat_id}_60"),
            InlineKeyboardButton(text="🚫 O'chirish", callback_data=f"gg_mt_{chat_id}_0")
        ]
    ])

@router.message(Command("guard"), F.chat.type.in_({"group", "supergroup"}))
async def cmd_group_guard(message: Message):
    if not message.from_user:
        return
    try:
        member = await bot.get_chat_member(message.chat.id, message.from_user.id)
        if member.status not in ["administrator", "creator"] and message.from_user.id != ADMIN_ID:
            return
    except Exception:
        return

    if not await is_user_fully_subscribed(message.from_user.id):
        me = await bot.get_me()
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔓 Botga kirib obunani tasdiqlash", url=f"https://t.me/{me.username}?start=guard")]
        ])
        await message.reply(
            "🔒 <b>Guruh himoyasidan foydalanish uchun avval botdagi majburiy obuna kanallariga obuna bo'lib tasdiqlang!</b>",
            parse_mode="HTML",
            reply_markup=kb
        )
        return

    chat_id_str = str(message.chat.id)
    data = load_data()
    grp_cfg = data["managed_groups"].setdefault(chat_id_str, {
        "title": message.chat.title or "Guruh",
        "owner_id": message.from_user.id,
        "anti_swear": True,
        "anti_ads": True,
        "mute_minutes": 10
    })
    grp_cfg["owner_id"] = message.from_user.id
    grp_cfg["title"] = message.chat.title or "Guruh"
    save_data(data)

    await message.reply(
        f"🛡 <b>{message.chat.title} — Guruh Himoyasi Sozlamalari</b>\n\n"
        f"• So'kinish/XXX filtri: <b>{'Yoqilgan' if grp_cfg['anti_swear'] else 'O‘chirilgan'}</b>\n"
        f"• Reklama/Havola filtri: <b>{'Yoqilgan' if grp_cfg['anti_ads'] else 'O‘chirilgan'}</b>\n"
        f"• Vaqtinchalik bloklash (Mute): <b>{grp_cfg['mute_minutes']} daqiqa</b>",
        parse_mode="HTML",
        reply_markup=build_group_guard_kb(chat_id_str, grp_cfg)
    )

@router.callback_query(F.data.startswith("gg_"))
async def cb_group_guard_setting(call: CallbackQuery):
    try:
        member = await bot.get_chat_member(call.message.chat.id, call.from_user.id)
        if member.status not in ["administrator", "creator"] and call.from_user.id != ADMIN_ID:
            await call.answer("Faqat guruh adminlari o'zgartira oladi!", show_alert=True)
            return
    except Exception:
        return

    if not await is_user_fully_subscribed(call.from_user.id):
        await call.answer("❗️ Avval botdagi majburiy obuna kanallariga obuna bo'ling!", show_alert=True)
        return

    parts = call.data.split("_")
    action = parts[1]
    chat_id_str = parts[2]
    data = load_data()
    grp_cfg = data["managed_groups"].setdefault(chat_id_str, {
        "title": call.message.chat.title or "Guruh",
        "owner_id": call.from_user.id,
        "anti_swear": True,
        "anti_ads": True,
        "mute_minutes": 10
    })
    grp_cfg["owner_id"] = call.from_user.id

    if action == "sw":
        grp_cfg["anti_swear"] = not grp_cfg.get("anti_swear", True)
    elif action == "ad":
        grp_cfg["anti_ads"] = not grp_cfg.get("anti_ads", True)
    elif action == "mt":
        grp_cfg["mute_minutes"] = int(parts[3])

    save_data(data)
    await call.message.edit_text(
        f"🛡 <b>{call.message.chat.title} — Guruh Himoyasi Sozlamalari</b>\n\n"
        f"• So'kinish/XXX filtri: <b>{'Yoqilgan' if grp_cfg['anti_swear'] else 'O‘chirilgan'}</b>\n"
        f"• Reklama/Havola filtri: <b>{'Yoqilgan' if grp_cfg['anti_ads'] else 'O‘chirilgan'}</b>\n"
        f"• Vaqtinchalik bloklash (Mute): <b>{grp_cfg['mute_minutes']} daqiqa</b>",
        parse_mode="HTML",
        reply_markup=build_group_guard_kb(chat_id_str, grp_cfg)
    )
    await call.answer("✅ Saqlandi!")

# ================= BUYURTMANI YAKUNLASH YORDAMCHISI =================
async def finalize_order(message: Message, state: FSMContext, user_data: dict, photo_id: str | None = None):
    data = load_data()
    order_id = len(data["orders"]) + 1
    is_gift = user_data.get("is_gift", False)
    is_free = is_free_price(user_data["pkg_price"])

    order = {
        "order_id": order_id,
        "user_id": message.from_user.id,
        "username": user_data["username"],
        "is_gift": is_gift,
        "is_free": is_free,
        "pkg_cat": user_data.get("pkg_cat", "💎 Olmoslar"),
        "pkg_name": user_data["pkg_name"],
        "pkg_price": user_data["pkg_price"],
        "ff_id": user_data["ff_id"],
        "photo_id": photo_id,
        "status": "pending"
    }
    data["orders"].append(order)
    save_data(data)
    await state.clear()

    if is_free:
        await message.answer(
            "🆓 <b>Bepul (Tekin / Free) buyurtmangiz qabul qilindi!</b>\n"
            "To'lov cheki talab qilinmaydi — tez orada admin tekshirib yuboradi.",
            parse_mode="HTML",
            reply_markup=main_menu(message.from_user.id)
        )
    else:
        await message.answer(
            "✅ Chek rasmi qabul qilindi! Tez orada admin tekshirib buyurtmangizni yuboradi.",
            reply_markup=main_menu(message.from_user.id)
        )

    ok_btn_text = "✅ Gift yuborildi" if is_gift else "✅ Almaz tushdi"
    admin_kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text=ok_btn_text, callback_data=f"ord_ok_{order_id}"),
            InlineKeyboardButton(text="❌ Tushmadi (Bekor)", callback_data=f"ord_no_{order_id}")
        ]
    ])
    id_line = "🎁 Turi: <b>Shaxsiy Gift</b>\n" if is_gift else f"🎮 Free Fire ID: <code>{order['ff_id']}</code>\n"
    free_badge = "🆓 <b>BEPUL / TEKIN BUYURTMA (Cheksiz)</b>\n" if is_free else ""
    caption = (
        f"🆕 <b>Yangi buyurtma #{order_id}</b>\n"
        f"{free_badge}"
        f"📂 Bo'lim: {order['pkg_cat']}\n"
        f"👤 Mijoz: {order['username']}\n"
        f"💎 Paket/Gift: {order['pkg_name']} — <b>{order['pkg_price']}</b>\n"
        f"{id_line}"
        f"⏳ Holati: <b>Tushmagan (Kutilmoqda)</b>"
    )
    if photo_id:
        await bot.send_photo(ADMIN_ID, photo=photo_id, caption=caption, parse_mode="HTML", reply_markup=admin_kb)
    else:
        await bot.send_message(ADMIN_ID, text=caption, parse_mode="HTML", reply_markup=admin_kb)

    if data.get("report_group"):
        try:
            group_msg = (
                f"🟡 <b>YANGI BUYURTMA (HALI TUSHMAGAN) #{order_id}</b>\n"
                f"{free_badge}"
                f"📂 Bo'lim: {order['pkg_cat']}\n"
                f"👤 Mijoz: {order['username']}\n"
                f"💎 Paket/Gift: {order['pkg_name']} ({order['pkg_price']})\n"
                f"{id_line}"
                f"📌 Holat: ⏳ Tekshirilmoqda..."
            )
            await bot.send_message(data["report_group"], group_msg, parse_mode="HTML")
        except Exception as e:
            print(f"Guruhga yuborishda xatolik: {e}")

# ================= ASOSIY HANDLERLAR =================
@router.message(CommandStart(), F.chat.type == "private")
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    register_user(message.from_user.id)
    if not await ensure_subscribed(message):
        return
    await message.answer(
        "👋 Assalomu alaykum! <b>F2 bekuz ff (@bekuzff)</b> olmos do'koniga xush kelibsiz.\n"
        "Kerakli bo'limni tanlang:",
        parse_mode="HTML",
        reply_markup=main_menu(message.from_user.id)
    )

@router.message(F.text == "📺 YouTube: @bekuzff", F.chat.type == "private")
async def show_youtube_channel(message: Message):
    data = load_data()
    yt_list = data.get("force_sub", {}).get("youtube", [])
    url = yt_list[0]["url"] if yt_list else "https://www.youtube.com/@bekuzff?sub_confirmation=1"
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔴 F2 bekuz ff (@bekuzff) — Obuna bo'lish", url=url)]
    ])
    await message.answer(
        "📺 <b>Rasmiy YouTube kanalimiz:</b>\n\n"
        "🔥 Kanal: <b>F2 bekuz ff</b> (<code>@bekuzff</code>)\n"
        "Free Fire videolar, promokodlar va bepul olmos o'yinlari uchun obuna bo'ling!",
        parse_mode="HTML",
        reply_markup=kb
    )

@router.message(Command("setgroup"))
async def cmd_setgroup(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    if message.chat.type not in ["group", "supergroup"]:
        await message.answer("❗️ Bu buyruqni bot admin qilingan guruh ichida yozing.")
        return
    if not message.chat.username:
        await message.answer("❗️ Guruhda ommaviy username (@username) yo'q! Avval guruh sozlamalaridan username o'rnating.")
        return
    group_uname = f"@{message.chat.username}"
    data = load_data()
    data["report_group"] = group_uname
    save_data(data)
    await message.answer(f"✅ Ushbu guruh ({group_uname}) hisobot guruhi sifatida ulandi!")

# 🎁 Shaxsiy Giftlar Kolleksiyasi
@router.message(F.text == "🎁 Giftlar kolleksiyasi", F.chat.type == "private")
async def show_gift_collection(message: Message):
    if not await ensure_subscribed(message):
        return
    register_user(message.from_user.id)
    data = load_data()
    gifts = data.get("gifts", [])
    if not gifts:
        await message.answer("🎁 Hozircha shaxsiy giftlar kolleksiyasiga gift qo'shilmagan. Tez orada yangi giftlar qo'shiladi!")
        return

    await message.answer(f"🎁 <b>Shaxsiy Giftlar Kolleksiyasi</b> (Jami: {len(gifts)} ta):", parse_mode="HTML")
    for g in gifts:
        btn_txt = f"🆓 Tekin olish ({g['price']})" if is_free_price(g["price"]) else f"🛒 Sotib olish ({g['price']})"
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=btn_txt, callback_data=f"buygift_{g['id']}")]
        ])
        caption = (
            f"🎁 <b>{g['name']}</b>\n"
            f"💰 Narxi: <b>{g['price']}</b>\n"
            f"📌 Holati: <i>Mavjud</i>"
        )
        try:
            if g["media_type"] == "animation":
                await message.answer_animation(animation=g["file_id"], caption=caption, parse_mode="HTML", reply_markup=kb)
            else:
                await message.answer_photo(photo=g["file_id"], caption=caption, parse_mode="HTML", reply_markup=kb)
        except Exception:
            await message.answer(caption, parse_mode="HTML", reply_markup=kb)

@router.callback_query(F.data.startswith("buygift_"))
async def select_gift_to_buy(call: CallbackQuery, state: FSMContext):
    if not await ensure_subscribed(call):
        return
    gift_id = int(call.data.split("_")[1])
    data = load_data()
    gift = next((g for g in data.get("gifts", []) if g["id"] == gift_id), None)
    if not gift:
        await call.answer("Bu gift topilmadi!", show_alert=True)
        return

    await state.update_data(
        is_gift=True,
        pkg_cat="🎁 Shaxsiy Giftlar Kolleksiyasi",
        pkg_name=gift["name"],
        pkg_price=gift["price"],
        ff_id="Telegram Gift"
    )
    await state.set_state(OrderState.waiting_username)

    if call.from_user.username:
        kb = ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text=f"@{call.from_user.username}")],
                [KeyboardButton(text="🔙 Bekor qilish")]
            ],
            resize_keyboard=True
        )
        await call.message.answer(
            f"🎁 Tanlangan gift: <b>{gift['name']} ({gift['price']})</b>\n\n"
            f"👤 Giftni qabul qiluvchi Telegram <b>username</b>'ingizni kiriting (masalan: <code>@bekuzff</code>)\n"
            f"yoki pastdagi tugmani bosing:",
            parse_mode="HTML",
            reply_markup=kb
        )
    else:
        kb = ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text="🔙 Bekor qilish")]],
            resize_keyboard=True
        )
        await call.message.answer(
            f"🎁 Tanlangan gift: <b>{gift['name']} ({gift['price']})</b>\n\n"
            f"👤 Giftni qabul qiluvchi Telegram <b>username</b>'ingizni kiriting (masalan: <code>@bekuzff</code>):",
            parse_mode="HTML",
            reply_markup=kb
        )
    await call.answer()

# 1. 💎 Olmos narxlari
@router.message(F.text == "💎 Olmos narxlari", F.chat.type == "private")
async def show_price_categories(message: Message):
    if not await ensure_subscribed(message):
        return
    register_user(message.from_user.id)
    await message.answer(
        "💎 Qaysi bo'lim narxlarini ko'rmoqchisiz? Tanlang:",
        reply_markup=categories_kb("pricecat")
    )

@router.callback_query(F.data.startswith("pricecat_"))
async def show_prices_by_cat(call: CallbackQuery):
    if not await ensure_subscribed(call):
        return
    cat_key = call.data.split("_", 1)[1]
    cat_title = CATEGORIES.get(cat_key, "💎 Olmoslar")
    data = load_data()
    pkgs = [p for p in data["packages"] if p.get("category") == cat_key]

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🛒 Shu bo'limdan buyurtma berish", callback_data=f"buycat_{cat_key}")],
        [InlineKeyboardButton(text="🔙 Bo'limlarga qaytish", callback_data="back_pricecats")]
    ])

    if not pkgs:
        await call.message.edit_text(
            f"<b>{cat_title}</b>\n\nHozircha bu bo'limga paketlar qo'shilmagan.",
            parse_mode="HTML",
            reply_markup=kb
        )
        await call.answer()
        return

    text = f"<b>{cat_title} — Mavjud Paketlar va Narxlari:</b>\n\n"
    for pkg in pkgs:
        tag = " 🆓" if is_free_price(pkg["price"]) else ""
        text += f"🔹 {pkg['name']} — <b>{pkg['price']}</b>{tag}\n"
    await call.message.edit_text(text, parse_mode="HTML", reply_markup=kb)
    await call.answer()

@router.callback_query(F.data == "back_pricecats")
async def back_to_price_cats(call: CallbackQuery):
    if not await ensure_subscribed(call):
        return
    await call.message.edit_text(
        "💎 Qaysi bo'lim narxlarini ko'rmoqchisiz? Tanlang:",
        reply_markup=categories_kb("pricecat")
    )
    await call.answer()

# 2. 🛒 Buyurtma berish
@router.message(F.text == "🛒 Buyurtma berish", F.chat.type == "private")
async def start_order(message: Message, state: FSMContext):
    if not await ensure_subscribed(message):
        return
    await state.clear()
    register_user(message.from_user.id)
    await message.answer(
        "🛒 Qaysi bo'limdan olmos olmoqchisiz? Tanlang:",
        reply_markup=categories_kb("buycat")
    )

@router.callback_query(F.data.startswith("buycat_"))
async def select_buy_category(call: CallbackQuery):
    if not await ensure_subscribed(call):
        return
    cat_key = call.data.split("_", 1)[1]
    cat_title = CATEGORIES.get(cat_key, "💎 Olmoslar")
    data = load_data()
    pkgs = [p for p in data["packages"] if p.get("category") == cat_key]

    if not pkgs:
        await call.answer("Bu bo'limda hozircha paketlar yo'q!", show_alert=True)
        return

    buttons = [
        [InlineKeyboardButton(text=f"{p['name']} ({p['price']})", callback_data=f"buy_{p['id']}")]
        for p in pkgs
    ]
    buttons.append([InlineKeyboardButton(text="🔙 Bo'limlarga qaytish", callback_data="back_buycats")])

    await call.message.edit_text(
        f"<b>{cat_title}</b>\nQaysi paketni tanlaysiz?",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons)
    )
    await call.answer()

@router.callback_query(F.data == "back_buycats")
async def back_to_buy_cats(call: CallbackQuery):
    if not await ensure_subscribed(call):
        return
    await call.message.edit_text(
        "🛒 Qaysi bo'limdan olmos olmoqchisiz? Tanlang:",
        reply_markup=categories_kb("buycat")
    )
    await call.answer()

@router.callback_query(F.data.startswith("buy_"))
async def select_package(call: CallbackQuery, state: FSMContext):
    if not await ensure_subscribed(call):
        return
    pkg_id = int(call.data.split("_")[1])
    data = load_data()
    pkg = next((p for p in data["packages"] if p["id"] == pkg_id), None)
    if not pkg:
        await call.answer("Paket topilmadi!", show_alert=True)
        return
    cat_title = CATEGORIES.get(pkg.get("category", "oddiy"), "💎 Olmoslar")
    await state.update_data(is_gift=False, pkg_name=pkg["name"], pkg_price=pkg["price"], pkg_cat=cat_title)
    await state.set_state(OrderState.waiting_ff_id)
    cancel_kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="🔙 Bekor qilish")]],
        resize_keyboard=True
    )
    free_note = "\n🆓 <i>Bu paket bepul — to'lov cheki so'ralmaydi!</i>" if is_free_price(pkg["price"]) else ""
    await call.message.answer(
        f"✅ Bo'lim: <b>{cat_title}</b>\n"
        f"✅ Paket: <b>{pkg['name']} ({pkg['price']})</b>{free_note}\n\n"
        f"🎮 Endi Free Fire o'yin ID raqamingizni yozing (kamida 8 ta raqam):",
        parse_mode="HTML",
        reply_markup=cancel_kb
    )
    await call.answer()

@router.message(OrderState.waiting_ff_id, F.text == "🔙 Bekor qilish")
@router.message(OrderState.waiting_username, F.text == "🔙 Bekor qilish")
@router.message(OrderState.waiting_receipt, F.text == "🔙 Bekor qilish")
async def cancel_order(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("❌ Buyurtma bekor qilindi.", reply_markup=main_menu(message.from_user.id))

@router.message(OrderState.waiting_ff_id)
async def get_ff_id(message: Message, state: FSMContext):
    if not message.text:
        await message.answer("❗️ Iltimos, Free Fire ID raqamingizni faqat raqamlarda kiriting (kamida 8 ta son):")
        return
    ff_id_clean = message.text.strip()
    if not ff_id_clean.isdigit() or len(ff_id_clean) < 8:
        await message.answer("❗️ Noto'g'ri ID! Free Fire ID kamida <b>8 ta raqamdan</b> iborat bo'lishi kerak. Qaytadan kiriting:", parse_mode="HTML")
        return

    await state.update_data(ff_id=ff_id_clean)
    await state.set_state(OrderState.waiting_username)

    if message.from_user.username:
        kb = ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text=f"@{message.from_user.username}")],
                [KeyboardButton(text="🔙 Bekor qilish")]
            ],
            resize_keyboard=True
        )
        await message.answer(
            "👤 Bog'lanish uchun Telegram <b>username</b>'ingizni kiriting (masalan: <code>@bekuzff</code>)\n"
            "yoki pastdagi tugmani bosing:",
            parse_mode="HTML",
            reply_markup=kb
        )
    else:
        kb = ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text="🔙 Bekor qilish")]],
            resize_keyboard=True
        )
        await message.answer(
            "👤 Bog'lanish uchun Telegram <b>username</b>'ingizni kiriting (masalan: <code>@bekuzff</code>):",
            parse_mode="HTML",
            reply_markup=kb
        )

@router.message(OrderState.waiting_username)
async def get_user_username(message: Message, state: FSMContext):
    if not message.text or len(message.text.strip()) < 3:
        await message.answer("❗️ Iltimos, to'g'ri username kiriting (masalan: <code>@username</code>):", parse_mode="HTML")
        return

    uname = normalize_username(message.text)
    if len(uname) < 4 or " " in uname:
        await message.answer("❗️ Username noto'g'ri formatda. Qaytadan kiriting (masalan: <code>@username</code>):", parse_mode="HTML")
        return

    await state.update_data(username=uname)
    user_data = await state.get_data()

    if is_free_price(user_data.get("pkg_price", "")):
        await finalize_order(message, state, user_data, photo_id=None)
        return

    data = load_data()
    await state.set_state(OrderState.waiting_receipt)
    cancel_kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="🔙 Bekor qilish")]],
        resize_keyboard=True
    )
    await message.answer(
        f"💳 Quyidagi karta raqamiga to'lov qiling va <b>chek rasmini (skrinshot)</b> shu yerga tashlang:\n\n"
        f"<code>{data['card']}</code>\n\n"
        f"⚠️ <i>Faqat rasm (skrinshot) qabul qilinadi!</i>",
        parse_mode="HTML",
        reply_markup=cancel_kb
    )

@router.message(OrderState.waiting_receipt, F.photo)
async def get_receipt(message: Message, state: FSMContext):
    user_data = await state.get_data()
    photo_id = message.photo[-1].file_id
    await finalize_order(message, state, user_data, photo_id=photo_id)

@router.message(OrderState.waiting_receipt)
async def wrong_receipt(message: Message):
    await message.answer("❗️ Chek rasmini tashlashingiz zarur! Matn yoki boshqa fayl qabul qilinmaydi, iltimos to'lov chekining <b>rasmini</b> yuboring:", parse_mode="HTML")

@router.callback_query(F.data.startswith("ord_"))
async def process_order(call: CallbackQuery):
    if call.from_user.id != ADMIN_ID:
        return
    _, action, order_id_str = call.data.split("_")
    order_id = int(order_id_str)
    data = load_data()
    order = next((o for o in data["orders"] if o["order_id"] == order_id), None)

    if not order:
        await call.answer("Buyurtma topilmadi!", show_alert=True)
        return

    is_gift = order.get("is_gift", False)
    title_done = "GIFT YUBORILDI!" if is_gift else "ALMAZ TUSHDI!"
    id_line = f"👤 Qabul qiluvchi: {order['username']}\n" if is_gift else f"🎮 Free Fire ID: <code>{order['ff_id']}</code>\n"

    if action == "ok":
        order["status"] = "done"
        save_data(data)
        if call.message.photo:
            await call.message.edit_caption(
                caption=(call.message.caption or "") + f"\n\n✅ <b>TASDIQLANDI ({title_done})</b>",
                parse_mode="HTML"
            )
        else:
            await call.message.edit_text(
                text=(call.message.text or "") + f"\n\n✅ <b>TASDIQLANDI ({title_done})</b>",
                parse_mode="HTML"
            )

        try:
            user_caption = (
                f"✅ <b>{title_done} (#{order_id})</b>\n\n"
                f"{id_line}"
                f"💎 Nomi: <b>{order['pkg_name']}</b>\n"
                f"📺 YouTube: @bekuzff\n"
                f"Xaridingiz uchun rahmat! 🙌"
            )
            await send_done_with_gif(order["user_id"], user_caption)
        except Exception:
            pass

        if data.get("report_group"):
            group_caption = (
                f"✅ <b>{title_done} (#{order_id})</b>\n"
                f"📂 Bo'lim: {order.get('pkg_cat', '')}\n"
                f"👤 Mijoz: {order['username']}\n"
                f"💎 Nomi: {order['pkg_name']} ({order['pkg_price']})\n"
                f"{id_line}"
                f"📊 Holat: <b>Muvaffaqiyatli bajarildi (@bekuzff)</b>"
            )
            await send_done_with_gif(data["report_group"], group_caption)

    elif action == "no":
        order["status"] = "rejected"
        save_data(data)
        if call.message.photo:
            await call.message.edit_caption(
                caption=(call.message.caption or "") + "\n\n❌ <b>BEKOR QILINDI (Tushmadi)</b>",
                parse_mode="HTML"
            )
        else:
            await call.message.edit_text(
                text=(call.message.text or "") + "\n\n❌ <b>BEKOR QILINDI (Tushmadi)</b>",
                parse_mode="HTML"
            )

        try:
            await bot.send_message(
                order["user_id"],
                f"❌ Kechirasiz, #{order_id} raqamli buyurtmangiz bekor qilindi. Savollar bo'lsa adminga yozing."
            )
        except Exception:
            pass

        if data.get("report_group"):
            try:
                await bot.send_message(
                    data["report_group"],
                    f"❌ <b>BUYURTMA BEKOR QILINDI / TUSHMADI (#{order_id})</b>\n"
                    f"📂 Bo'lim: {order.get('pkg_cat', '')}\n"
                    f"👤 Mijoz: {order['username']}\n"
                    f"💎 Nomi: {order['pkg_name']} ({order['pkg_price']})\n"
                    f"{id_line}"
                    f"📊 Holat: <b>Bekor qilindi</b>",
                    parse_mode="HTML"
                )
            except Exception as e:
                print(f"Guruhga yuborishda xatolik: {e}")

    await call.answer("Bajarildi!")

# 3. ✍️ Adminga yozish
@router.message(F.text == "✍️ Adminga yozish", F.chat.type == "private")
async def write_to_admin(message: Message, state: FSMContext):
    if not await ensure_subscribed(message):
        return
    await state.clear()
    await state.set_state(SupportState.waiting_message)
    cancel_kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="🔙 Bekor qilish")]],
        resize_keyboard=True
    )
    await message.answer(
        "✍️ Savolingiz yoki murojaatingizni yozib yuboring (rasm ham yuborishingiz mumkin).\n"
        "Xabaringiz to'g'ridan-to'g'ri adminga yetkaziladi:",
        reply_markup=cancel_kb
    )

@router.message(SupportState.waiting_message, F.text == "🔙 Bekor qilish")
async def cancel_support(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("❌ Murojaat bekor qilindi.", reply_markup=main_menu(message.from_user.id))

@router.message(SupportState.waiting_message)
async def forward_to_admin(message: Message, state: FSMContext):
    user = message.from_user
    uname = f"@{user.username}" if user.username else user.full_name
    header = (
        f"📩 <b>Yangi murojaat!</b>\n"
        f"👤 Kimdan: {uname}\n"
        f"🆔 ID: <code>{user.id}</code>\n"
        f"<i>(Javob berish uchun shu xabarga Reply qilib yozing)</i>\n"
        f"━━━━━━━━━━━━━━━━━━"
    )
    try:
        if message.photo:
            await bot.send_photo(
                ADMIN_ID,
                photo=message.photo[-1].file_id,
                caption=f"{header}\n{message.caption or ''}",
                parse_mode="HTML"
            )
        elif message.text:
            await bot.send_message(
                ADMIN_ID,
                f"{header}\n💬 Xabar: {message.text}",
                parse_mode="HTML"
            )
        else:
            await bot.send_message(ADMIN_ID, header, parse_mode="HTML")
            await message.forward(ADMIN_ID)

        await state.clear()
        await message.answer(
            "✅ Xabaringiz adminga yuborildi! Tez orada javob beriladi.",
            reply_markup=main_menu(user.id)
        )
    except Exception as e:
        await message.answer(f"❗️ Xabar yuborishda xatolik yuz berdi: {e}", reply_markup=main_menu(user.id))
        await state.clear()

@router.message(F.from_user.id == ADMIN_ID, F.reply_to_message, F.chat.type == "private")
async def admin_reply_user(message: Message):
    replied = message.reply_to_message
    text_source = replied.text or replied.caption or ""
    if "🆔 ID:" in text_source:
        try:
            target_id = int(text_source.split("🆔 ID:")[1].split("\n")[0].strip())
            await bot.send_message(
                target_id,
                f"👨‍💻 <b>Admin javobi:</b>\n\n{message.text}",
                parse_mode="HTML"
            )
            await message.answer("✅ Javob foydalanuvchiga yuborildi.")
        except Exception as e:
            await message.answer(f"❗️ Javob yuborib bo'lmadi: {e}")

# 4. ℹ️ Yordam
@router.message(F.text == "ℹ️ Yordam", F.chat.type == "private")
async def show_help(message: Message):
    if not await ensure_subscribed(message):
        return
    data = load_data()
    await message.answer(data["help_text"], parse_mode="HTML")

# 5. 👑 KENGAYTIRILGAN ADMIN PANEL
def admin_panel_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💳 Karta raqamini o'zgartirish", callback_data="adm_card")],
        [InlineKeyboardButton(text="➕ Olmos paketi qo'shish", callback_data="adm_add_pkg")],
        [
            InlineKeyboardButton(text="✏️ Paket tahrirlash", callback_data="adm_edit_pkg"),
            InlineKeyboardButton(text="🗑 Paket o'chirish", callback_data="adm_del_pkg")
        ],
        [
            InlineKeyboardButton(text="🎁 Gift qo'shish", callback_data="adm_add_gift"),
            InlineKeyboardButton(text="🗑 Gift o'chirish", callback_data="adm_del_gift")
        ],
        [InlineKeyboardButton(text="📢 Majburiy obuna sozlamalari", callback_data="adm_fsub_menu")],
        [InlineKeyboardButton(text="🛡 Guruh himoyasi (So'kinish/Reklama/Mute)", callback_data="adm_guard_menu")],
        [InlineKeyboardButton(text="📥 Kutilayotgan buyurtmalar", callback_data="adm_pending")],
        [InlineKeyboardButton(text="📊 Tushgan / Tushmagan almazlar", callback_data="adm_stats")],
        [InlineKeyboardButton(text="📌 Hisobot guruhini sozlash", callback_data="adm_set_group")],
        [
            InlineKeyboardButton(text="📣 Xabar tarqatish", callback_data="adm_broadcast"),
            InlineKeyboardButton(text="📝 Yordam matni", callback_data="adm_edit_help")
        ],
        [InlineKeyboardButton(text="🎬 'Almaz tushdi' GIFini almashtirish", callback_data="adm_set_gif")]
    ])

@router.message(F.text == "👑 Admin Panel", F.chat.type == "private")
async def open_admin_panel(message: Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return
    await state.clear()
    data = load_data()
    grp = data.get("report_group") or "Ulanmagan"
    fsub = data.get("force_sub", {})
    fsub_st = "✅ Yoqilgan" if fsub.get("enabled", True) else "❌ O'chirilgan"
    guard = data.get("group_guard", {})
    guard_st = "✅ Yoqilgan" if guard.get("enabled", True) else "❌ O'chirilgan"

    await message.answer(
        f"👑 <b>F2 bekuz ff (@bekuzff) — Admin Panel</b>\n\n"
        f"💳 Karta: <code>{data['card']}</code>\n"
        f"📌 Hisobot guruhi: <code>{grp}</code>\n"
        f"📢 Majburiy obuna: <b>{fsub_st}</b> (TG: {len(fsub.get('telegram', []))} | YT: {len(fsub.get('youtube', []))})\n"
        f"🛡 Guruh himoyasi: <b>{guard_st}</b> (Ulangan guruhlar: {len(data.get('managed_groups', {}))} ta)\n"
        f"👥 Jami foydalanuvchilar: <b>{len(data.get('users', []))} ta</b>",
        parse_mode="HTML",
        reply_markup=admin_panel_kb()
    )

# ---------- MAJBURIY OBUNA ADMIN SOZLAMALARI ----------
def fsub_menu_kb(data):
    fsub = data.get("force_sub", {})
    toggle_txt = "🔴 Majburiy obunani O'CHIRISH" if fsub.get("enabled", True) else "🟢 Majburiy obunani YOQISH"
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=toggle_txt, callback_data="fsub_toggle")],
        [
            InlineKeyboardButton(text="➕ Telegram kanal qo'shish", callback_data="fsub_add_tg"),
            InlineKeyboardButton(text="🗑 Telegram kanal o'chirish", callback_data="fsub_del_tg")
        ],
        [
            InlineKeyboardButton(text="➕ YouTube kanal qo'shish", callback_data="fsub_add_yt"),
            InlineKeyboardButton(text="🗑 YouTube kanal o'chirish", callback_data="fsub_del_yt")
        ],
        [InlineKeyboardButton(text="🔄 Obuna keshini tozalash (hammadan qayta so'rash)", callback_data="fsub_reset_yt")],
        [InlineKeyboardButton(text="🔙 Admin Panelga qaytish", callback_data="back_admin_main")]
    ])

@router.callback_query(F.data == "adm_fsub_menu")
async def adm_fsub_menu(call: CallbackQuery):
    data = load_data()
    fsub = data.get("force_sub", {})
    status = "✅ YOQILGAN" if fsub.get("enabled", True) else "❌ O'CHIRILGAN"
    tg_list = "\n".join([f"  • {c['name']} ({c['username']})" for c in fsub.get("telegram", [])]) or "  <i>Qo'shilmagan</i>"
    yt_list = "\n".join([f"  • {y['name']} — {y['url']}" for y in fsub.get("youtube", [])]) or "  <i>Qo'shilmagan</i>"

    await call.message.edit_text(
        f"📢 <b>Majburiy Obuna Sozlamalari</b>\n\n"
        f"Holati: <b>{status}</b>\n\n"
        f"<b>Telegram kanallar/guruhlar:</b>\n{tg_list}\n\n"
        f"<b>YouTube kanallar:</b>\n{yt_list}\n\n"
        f"⚠️ <i>Eslatma: Telegram kanallarni tekshirish uchun bot o'sha kanalga Admin qilingan bo'lishi kerak.</i>",
        parse_mode="HTML",
        reply_markup=fsub_menu_kb(data)
    )
    await call.answer()

@router.callback_query(F.data == "fsub_toggle")
async def fsub_toggle(call: CallbackQuery):
    data = load_data()
    data["force_sub"]["enabled"] = not data["force_sub"].get("enabled", True)
    save_data(data)
    await adm_fsub_menu(call)

@router.callback_query(F.data == "fsub_reset_yt")
async def fsub_reset_yt(call: CallbackQuery):
    data = load_data()
    data["yt_confirmed_users"] = []
    save_data(data)
    await call.answer("✅ Barcha foydalanuvchilardan YouTube obuna qaytadan so'raladigan qilindi!", show_alert=True)

@router.callback_query(F.data == "fsub_add_tg")
async def fsub_add_tg_start(call: CallbackQuery, state: FSMContext):
    await state.set_state(AdminState.waiting_sub_tg_uname)
    await call.message.answer(
        "📢 Qo'shmoqchi bo'lgan Telegram kanal yoki guruhning <b>@username</b> manzilini yuboring\n"
        "(masalan: <code>@bekuz_kanal</code>):",
        parse_mode="HTML"
    )
    await call.answer()

@router.message(AdminState.waiting_sub_tg_uname)
async def fsub_add_tg_uname(message: Message, state: FSMContext):
    uname = normalize_username(message.text or "")
    if len(uname) < 4:
        await message.answer("❗️ Noto'g'ri username. Masalan: <code>@bekuz_kanal</code> ko'rinishida yuboring:", parse_mode="HTML")
        return
    await state.update_data(tg_uname=uname)
    await state.set_state(AdminState.waiting_sub_tg_name)
    await message.answer("📝 Tugmada ko'rinadigan kanal nomini yozing (masalan: <code>Rasmiy Telegram Kanal</code>):", parse_mode="HTML")

@router.message(AdminState.waiting_sub_tg_name)
async def fsub_add_tg_name(message: Message, state: FSMContext):
    st = await state.get_data()
    data = load_data()
    tg_list = data["force_sub"]["telegram"]
    new_id = max([c["id"] for c in tg_list], default=0) + 1
    tg_list.append({"id": new_id, "username": st["tg_uname"], "name": message.text.strip()})
    save_data(data)
    await state.clear()
    await message.answer(
        f"✅ Telegram kanal ({st['tg_uname']}) majburiy obunaga qo'shildi!\n"
        f"<i>Botni ushbu kanalga admin qilib qo'yishni unutmang.</i>",
        parse_mode="HTML",
        reply_markup=main_menu(message.from_user.id)
    )

@router.callback_query(F.data == "fsub_del_tg")
async def fsub_del_tg_list(call: CallbackQuery):
    data = load_data()
    tg_list = data["force_sub"].get("telegram", [])
    if not tg_list:
        await call.answer("O'chirish uchun Telegram kanal yo'q!", show_alert=True)
        return
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"❌ {c['name']} ({c['username']})", callback_data=f"del_fsub_tg_{c['id']}")]
        for c in tg_list
    ])
    await call.message.answer("O'chirmoqchi bo'lgan Telegram kanalni bosing:", reply_markup=kb)
    await call.answer()

@router.callback_query(F.data.startswith("del_fsub_tg_"))
async def fsub_del_tg_confirm(call: CallbackQuery):
    cid = int(call.data.split("_")[-1])
    data = load_data()
    data["force_sub"]["telegram"] = [c for c in data["force_sub"]["telegram"] if c["id"] != cid]
    save_data(data)
    await call.message.edit_text("✅ Telegram kanal majburiy obunadan o'chirildi.")
    await call.answer()

@router.callback_query(F.data == "fsub_add_yt")
async def fsub_add_yt_start(call: CallbackQuery, state: FSMContext):
    await state.set_state(AdminState.waiting_sub_yt_url)
    await call.message.answer(
        "📺 YouTube kanal havolasini (linkini) yuboring\n"
        "(masalan: <code>https://www.youtube.com/@bekuzff?sub_confirmation=1</code>):",
        parse_mode="HTML"
    )
    await call.answer()

@router.message(AdminState.waiting_sub_yt_url)
async def fsub_add_yt_url(message: Message, state: FSMContext):
    url = (message.text or "").strip()
    if not url.startswith("http"):
        await message.answer("❗️ Havola `https://` bilan boshlanishi kerak. Qaytadan yuboring:")
        return
    await state.update_data(yt_url=url)
    await state.set_state(AdminState.waiting_sub_yt_name)
    await message.answer("📝 Tugmada ko'rinadigan YouTube kanal nomini yozing (masalan: <code>F2 bekuz ff (@bekuzff)</code>):", parse_mode="HTML")

@router.message(AdminState.waiting_sub_yt_name)
async def fsub_add_yt_name(message: Message, state: FSMContext):
    st = await state.get_data()
    data = load_data()
    yt_list = data["force_sub"]["youtube"]
    new_id = max([y["id"] for y in yt_list], default=0) + 1
    yt_list.append({"id": new_id, "url": st["yt_url"], "name": message.text.strip()})
    save_data(data)
    await state.clear()
    await message.answer("✅ YouTube kanal majburiy obunaga qo'shildi!", reply_markup=main_menu(message.from_user.id))

@router.callback_query(F.data == "fsub_del_yt")
async def fsub_del_yt_list(call: CallbackQuery):
    data = load_data()
    yt_list = data["force_sub"].get("youtube", [])
    if not yt_list:
        await call.answer("O'chirish uchun YouTube kanal yo'q!", show_alert=True)
        return
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"❌ {y['name']}", callback_data=f"del_fsub_yt_{y['id']}")]
        for y in yt_list
    ])
    await call.message.answer("O'chirmoqchi bo'lgan YouTube kanalni bosing:", reply_markup=kb)
    await call.answer()

@router.callback_query(F.data.startswith("del_fsub_yt_"))
async def fsub_del_yt_confirm(call: CallbackQuery):
    yid = int(call.data.split("_")[-1])
    data = load_data()
    data["force_sub"]["youtube"] = [y for y in data["force_sub"]["youtube"] if y["id"] != yid]
    save_data(data)
    await call.message.edit_text("✅ YouTube kanal majburiy obunadan o'chirildi.")
    await call.answer()

# ---------- GURUH HIMOYASI ADMIN SOZLAMALARI ----------
def guard_menu_kb(data):
    g = data.get("group_guard", {})
    s_txt = "✅ So'kinish & XXX filtri: YOQILGAN" if g.get("anti_swear", True) else "❌ So'kinish & XXX filtri: O'CHIRILGAN"
    a_txt = "✅ Reklama filtri: YOQILGAN" if g.get("anti_ads", True) else "❌ Reklama filtri: O'CHIRILGAN"
    m_min = g.get("mute_minutes", 10)
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=s_txt, callback_data="guard_toggle_swear")],
        [InlineKeyboardButton(text=a_txt, callback_data="guard_toggle_ads")],
        [InlineKeyboardButton(text=f"⏳ Standart Mute vaqti: {m_min} daqiqa", callback_data="guard_set_mute")],
        [InlineKeyboardButton(text="➕ Taqiqlangan so'z qo'shish", callback_data="guard_add_word")],
        [InlineKeyboardButton(text="🔙 Admin Panelga qaytish", callback_data="back_admin_main")]
    ])

@router.callback_query(F.data == "adm_guard_menu")
async def adm_guard_menu(call: CallbackQuery):
    data = load_data()
    g = data.get("group_guard", {})
    words_count = len(g.get("bad_words", []))
    m_min = g.get("mute_minutes", 10)
    grps_count = len(data.get("managed_groups", {}))
    await call.message.edit_text(
        f"🛡 <b>Global Guruh Himoyasi Sozlamalari</b>\n\n"
        f"Majburiy obunani tasdiqlagan foydalanuvchilar botni o'z guruhlariga admin qilganda, "
        f"ushbu so'zlar bazasi va filtrlar barcha ulangan guruhlarda (<b>{grps_count} ta</b>) ishlaydi.\n\n"
        f"⏳ Standart bloklash: <b>{m_min} daqiqa</b>\n"
        f"📚 Bazadagi taqiqlangan so'zlar: <b>{words_count} ta</b>",
        parse_mode="HTML",
        reply_markup=guard_menu_kb(data)
    )
    await call.answer()

@router.callback_query(F.data == "guard_toggle_swear")
async def guard_toggle_swear(call: CallbackQuery):
    data = load_data()
    data["group_guard"]["anti_swear"] = not data["group_guard"].get("anti_swear", True)
    save_data(data)
    await adm_guard_menu(call)

@router.callback_query(F.data == "guard_toggle_ads")
async def guard_toggle_ads(call: CallbackQuery):
    data = load_data()
    data["group_guard"]["anti_ads"] = not data["group_guard"].get("anti_ads", True)
    save_data(data)
    await adm_guard_menu(call)

@router.callback_query(F.data == "guard_set_mute")
async def guard_set_mute_start(call: CallbackQuery, state: FSMContext):
    await state.set_state(AdminState.waiting_mute_minutes)
    await call.message.answer(
        "⏳ Yangi ulangan guruhlar uchun standart bloklash (mute) vaqti necha daqiqa bo'lsin?\n"
        "Raqam yozing (masalan: <code>10</code> yoki o'chirish uchun <code>0</code>):",
        parse_mode="HTML"
    )
    await call.answer()

@router.message(AdminState.waiting_mute_minutes)
async def guard_set_mute_save(message: Message, state: FSMContext):
    txt = (message.text or "").strip()
    if not txt.isdigit():
        await message.answer("❗️ Iltimos, faqat daqiqa sonini raqamda yozing (masalan: <code>15</code>):", parse_mode="HTML")
        return
    mins = int(txt)
    data = load_data()
    data["group_guard"]["mute_minutes"] = mins
    save_data(data)
    await state.clear()
    msg = f"✅ Standart bloklash vaqti <b>{mins} daqiqa</b> etib belgilandi!" if mins > 0 else "✅ Vaqtinchalik bloklash o'chirildi."
    await message.answer(msg, parse_mode="HTML", reply_markup=main_menu(message.from_user.id))

@router.callback_query(F.data == "guard_add_word")
async def guard_add_word_start(call: CallbackQuery, state: FSMContext):
    await state.set_state(AdminState.waiting_bad_word)
    await call.message.answer("🤬 Barcha guruhlarda taqiqlanishi kerak bo'lgan yomon so'zni (yoki vergul bilan bir nechta so'zni) yozing:")
    await call.answer()

@router.message(AdminState.waiting_bad_word)
async def guard_add_word_save(message: Message, state: FSMContext):
    raw = (message.text or "").lower()
    new_words = [w.strip() for w in raw.split(",") if w.strip()]
    data = load_data()
    bw = data["group_guard"]["bad_words"]
    added = 0
    for w in new_words:
        if w not in bw:
            bw.append(w)
            added += 1
    save_data(data)
    await state.clear()
    await message.answer(f"✅ {added} ta yangi taqiqlangan so'z bazaga qo'shildi!", reply_markup=main_menu(message.from_user.id))

@router.callback_query(F.data == "back_admin_main")
async def back_admin_main(call: CallbackQuery):
    data = load_data()
    grp = data.get("report_group") or "Ulanmagan"
    fsub = data.get("force_sub", {})
    fsub_st = "✅ Yoqilgan" if fsub.get("enabled", True) else "❌ O'chirilgan"
    guard = data.get("group_guard", {})
    guard_st = "✅ Yoqilgan" if guard.get("enabled", True) else "❌ O'chirilgan"
    await call.message.edit_text(
        f"👑 <b>F2 bekuz ff (@bekuzff) — Admin Panel</b>\n\n"
        f"💳 Karta: <code>{data['card']}</code>\n"
        f"📌 Hisobot guruhi: <code>{grp}</code>\n"
        f"📢 Majburiy obuna: <b>{fsub_st}</b> (TG: {len(fsub.get('telegram', []))} | YT: {len(fsub.get('youtube', []))})\n"
        f"🛡 Guruh himoyasi: <b>{guard_st}</b> (Ulangan guruhlar: {len(data.get('managed_groups', {}))} ta)\n"
        f"👥 Jami foydalanuvchilar: <b>{len(data.get('users', []))} ta</b>",
        parse_mode="HTML",
        reply_markup=admin_panel_kb()
    )
    await call.answer()

# ---------- SHAXSIY GIFT QO'SHISH / O'CHIRISH ----------
@router.callback_query(F.data == "adm_add_gift")
async def adm_add_gift_start(call: CallbackQuery, state: FSMContext):
    await state.set_state(AdminState.waiting_gift_media)
    cancel_kb = ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="🔙 Bekor qilish")]], resize_keyboard=True)
    await call.message.answer(
        "🎁 Yangi gift qo'shish uchun avval giftning <b>rasmini</b> yoki <b>GIF (animatsiya)</b> faylini yuboring:",
        parse_mode="HTML",
        reply_markup=cancel_kb
    )
    await call.answer()

@router.message(AdminState.waiting_gift_media, F.text == "🔙 Bekor qilish")
@router.message(AdminState.waiting_gift_name, F.text == "🔙 Bekor qilish")
@router.message(AdminState.waiting_gift_price, F.text == "🔙 Bekor qilish")
async def adm_gift_cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("❌ Gift qo'shish bekor qilindi.", reply_markup=main_menu(message.from_user.id))

@router.message(AdminState.waiting_gift_media, F.photo)
async def adm_gift_photo(message: Message, state: FSMContext):
    await state.update_data(file_id=message.photo[-1].file_id, media_type="photo")
    await state.set_state(AdminState.waiting_gift_name)
    await message.answer("📝 Endi gift nomini yozing (masalan: <code>Plush Pepe #124</code>):", parse_mode="HTML")

@router.message(AdminState.waiting_gift_media, F.animation)
async def adm_gift_anim(message: Message, state: FSMContext):
    await state.update_data(file_id=message.animation.file_id, media_type="animation")
    await state.set_state(AdminState.waiting_gift_name)
    await message.answer("📝 Endi gift nomini yozing (masalan: <code>Plush Pepe #124</code>):", parse_mode="HTML")

@router.message(AdminState.waiting_gift_media)
async def adm_gift_media_wrong(message: Message):
    await message.answer("❗️ Iltimos, giftning <b>rasmini</b> yoki <b>GIF</b> faylini yuboring:", parse_mode="HTML")

@router.message(AdminState.waiting_gift_name)
async def adm_gift_name_save(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(AdminState.waiting_gift_price)
    await message.answer("💰 Gift narxini yozing (masalan: <code>45000 so'm</code> yoki bepul bo'lsa <code>Tekin</code> / <code>Free</code>):", parse_mode="HTML")

@router.message(AdminState.waiting_gift_price)
async def adm_gift_price_save(message: Message, state: FSMContext):
    st = await state.get_data()
    data = load_data()
    new_id = max([g["id"] for g in data.get("gifts", [])], default=0) + 1
    data["gifts"].append({
        "id": new_id,
        "name": st["name"],
        "price": message.text,
        "file_id": st["file_id"],
        "media_type": st["media_type"]
    })
    save_data(data)
    await state.clear()
    await message.answer(
        f"✅ <b>{st['name']}</b> shaxsiy giftlar kolleksiyasiga qo'shildi!",
        parse_mode="HTML",
        reply_markup=main_menu(message.from_user.id)
    )

@router.callback_query(F.data == "adm_del_gift")
async def adm_del_gift_list(call: CallbackQuery):
    data = load_data()
    gifts = data.get("gifts", [])
    if not gifts:
        await call.answer("Kolleksiyada o'chirish uchun gift yo'q!", show_alert=True)
        return
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"❌ {g['name']} ({g['price']})", callback_data=f"delg_{g['id']}")]
        for g in gifts
    ])
    await call.message.answer("O'chirmoqchi bo'lgan giftni tanlang:", reply_markup=kb)
    await call.answer()

@router.callback_query(F.data.startswith("delg_"))
async def adm_del_gift_confirm(call: CallbackQuery):
    gid = int(call.data.split("_")[1])
    data = load_data()
    data["gifts"] = [g for g in data.get("gifts", []) if g["id"] != gid]
    save_data(data)
    await call.message.edit_text("✅ Gift kolleksiyadan o'chirildi.")
    await call.answer()

# ---------- GIF ALMASHTIRISH ----------
@router.callback_query(F.data == "adm_set_gif")
async def adm_set_gif_start(call: CallbackQuery, state: FSMContext):
    await state.set_state(AdminState.waiting_gif)
    await call.message.answer("🎬 Yangi GIF yuboring (Telegramdagi tayyor GIF yoki `.gif` fayl):")
    await call.answer()

@router.message(AdminState.waiting_gif, F.animation)
async def adm_set_gif_save(message: Message, state: FSMContext):
    data = load_data()
    data["gif_file_id"] = message.animation.file_id
    save_data(data)
    await state.clear()
    await message.answer("✅ Yangi 'Almaz tushdi' GIF muvaffaqiyatli saqlandi!", reply_markup=main_menu(message.from_user.id))

@router.message(AdminState.waiting_gif)
async def adm_set_gif_wrong(message: Message):
    await message.answer("❗️ Iltimos, aynan GIF (animatsiya) yuboring:")

# ---------- KARTA, PAKETLAR, STATISTIKA ----------
@router.callback_query(F.data == "adm_card")
async def adm_card_start(call: CallbackQuery, state: FSMContext):
    await state.set_state(AdminState.waiting_card)
    await call.message.answer("💳 Yangi karta raqami va egasining ismini yuboring:")
    await call.answer()

@router.message(AdminState.waiting_card)
async def adm_card_save(message: Message, state: FSMContext):
    data = load_data()
    data["card"] = message.text
    save_data(data)
    await state.clear()
    await message.answer("✅ Karta ma'lumotlari yangilandi!", reply_markup=main_menu(message.from_user.id))

@router.callback_query(F.data == "adm_add_pkg")
async def adm_pkg_choose_cat(call: CallbackQuery):
    await call.message.answer(
        "📂 Yangi paketni qaysi bo'limga qo'shmoqchisiz? Tanlang:",
        reply_markup=categories_kb("addcat")
    )
    await call.answer()

@router.callback_query(F.data.startswith("addcat_"))
async def adm_pkg_start(call: CallbackQuery, state: FSMContext):
    cat_key = call.data.split("_", 1)[1]
    await state.update_data(category=cat_key)
    await state.set_state(AdminState.waiting_pkg_name)
    await call.message.answer(
        f"📂 Tanlandi: <b>{CATEGORIES[cat_key]}</b>\n\n"
        f"💎 Endi paket nomini yozing (masalan: <code>310 almaz</code>):",
        parse_mode="HTML"
    )
    await call.answer()

@router.message(AdminState.waiting_pkg_name)
async def adm_pkg_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(AdminState.waiting_pkg_price)
    await message.answer("💰 Paket narxini yozing (masalan: <code>15000 so'm</code> yoki bepul bo'lsa <code>Tekin</code> / <code>Free</code>):", parse_mode="HTML")

@router.message(AdminState.waiting_pkg_price)
async def adm_pkg_price(message: Message, state: FSMContext):
    st = await state.get_data()
    data = load_data()
    new_id = max([p["id"] for p in data["packages"]], default=0) + 1
    data["packages"].append({
        "id": new_id,
        "category": st["category"],
        "name": st["name"],
        "price": message.text
    })
    save_data(data)
    await state.clear()
    await message.answer(
        f"✅ <b>{CATEGORIES[st['category']]}</b> bo'limiga yangi paket qo'shildi!",
        parse_mode="HTML",
        reply_markup=main_menu(message.from_user.id)
    )

@router.callback_query(F.data == "adm_edit_pkg")
async def adm_edit_pkg_list(call: CallbackQuery):
    data = load_data()
    if not data["packages"]:
        await call.answer("Tahrirlash uchun paket yo'q!", show_alert=True)
        return
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text=f"✏️ [{CATEGORIES.get(p.get('category'), '')[:4]}] {p['name']} — {p['price']}",
            callback_data=f"editp_{p['id']}"
        )]
        for p in data["packages"]
    ])
    await call.message.answer("Tahrirlamoqchi bo'lgan paketni tanlang:", reply_markup=kb)
    await call.answer()

@router.callback_query(F.data.startswith("editp_"))
async def adm_edit_pkg_choose_field(call: CallbackQuery):
    pid = int(call.data.split("_")[1])
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="💰 Narxini o'zgartirish", callback_data=f"edprice_{pid}"),
            InlineKeyboardButton(text="📝 Nomini o'zgartirish", callback_data=f"edname_{pid}")
        ]
    ])
    await call.message.edit_text("Nimani o'zgartirmoqchisiz?", reply_markup=kb)
    await call.answer()

@router.callback_query(F.data.startswith("edprice_"))
async def adm_edit_price_start(call: CallbackQuery, state: FSMContext):
    pid = int(call.data.split("_")[1])
    await state.update_data(edit_pid=pid)
    await state.set_state(AdminState.waiting_edit_price)
    await call.message.answer("💰 Yangi narxni yozing (masalan: <code>18000 so'm</code> yoki <code>Tekin</code>):", parse_mode="HTML")
    await call.answer()

@router.message(AdminState.waiting_edit_price)
async def adm_edit_price_save(message: Message, state: FSMContext):
    st = await state.get_data()
    data = load_data()
    for p in data["packages"]:
        if p["id"] == st["edit_pid"]:
            p["price"] = message.text
            break
    save_data(data)
    await state.clear()
    await message.answer("✅ Paket narxi yangilandi!", reply_markup=main_menu(message.from_user.id))

@router.callback_query(F.data.startswith("edname_"))
async def adm_edit_name_start(call: CallbackQuery, state: FSMContext):
    pid = int(call.data.split("_")[1])
    await state.update_data(edit_pid=pid)
    await state.set_state(AdminState.waiting_edit_name)
    await call.message.answer("📝 Yangi paket nomini yozing:")
    await call.answer()

@router.message(AdminState.waiting_edit_name)
async def adm_edit_name_save(message: Message, state: FSMContext):
    st = await state.get_data()
    data = load_data()
    for p in data["packages"]:
        if p["id"] == st["edit_pid"]:
            p["name"] = message.text
            break
    save_data(data)
    await state.clear()
    await message.answer("✅ Paket nomi yangilandi!", reply_markup=main_menu(message.from_user.id))

@router.callback_query(F.data == "adm_del_pkg")
async def adm_del_pkg(call: CallbackQuery):
    data = load_data()
    if not data["packages"]:
        await call.answer("O'chirish uchun paket yo'q!", show_alert=True)
        return
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text=f"❌ [{CATEGORIES.get(p.get('category'), '')[:4]}] {p['name']} ({p['price']})",
            callback_data=f"delp_{p['id']}"
        )]
        for p in data["packages"]
    ])
    await call.message.answer("O'chirmoqchi bo'lgan paketni bosing:", reply_markup=kb)
    await call.answer()

@router.callback_query(F.data.startswith("delp_"))
async def adm_del_pkg_confirm(call: CallbackQuery):
    pid = int(call.data.split("_")[1])
    data = load_data()
    data["packages"] = [p for p in data["packages"] if p["id"] != pid]
    save_data(data)
    await call.message.edit_text("✅ Paket o'chirildi.")
    await call.answer()

@router.callback_query(F.data == "adm_pending")
async def adm_pending(call: CallbackQuery):
    data = load_data()
    pending = [o for o in data["orders"] if o["status"] == "pending"]
    if not pending:
        await call.answer("Hozircha kutilayotgan buyurtmalar yo'q!", show_alert=True)
        return
    for o in pending:
        is_g = o.get("is_gift", False)
        ok_txt = "✅ Gift yuborildi" if is_g else "✅ Almaz tushdi"
        kb = InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text=ok_txt, callback_data=f"ord_ok_{o['order_id']}"),
            InlineKeyboardButton(text="❌ Tushmadi (Bekor)", callback_data=f"ord_no_{o['order_id']}")
        ]])
        id_txt = "🎁 Shaxsiy Gift" if is_g else f"🎮 FF ID: <code>{o['ff_id']}</code>"
        free_txt = "🆓 <b>BEPUL / TEKIN</b>\n" if o.get("is_free") else ""
        cap = (
            f"⏳ <b>Kutilayotgan buyurtma #{o['order_id']}</b>\n"
            f"{free_txt}"
            f"📂 Bo'lim: {o.get('pkg_cat', '')}\n"
            f"👤 Mijoz: {o['username']}\n"
            f"💎 Nomi: {o['pkg_name']} ({o['pkg_price']})\n"
            f"{id_txt}"
        )
        if o.get("photo_id"):
            await call.message.answer_photo(photo=o["photo_id"], caption=cap, parse_mode="HTML", reply_markup=kb)
        else:
            await call.message.answer(text=cap, parse_mode="HTML", reply_markup=kb)
    await call.answer()

@router.callback_query(F.data == "adm_stats")
async def adm_stats(call: CallbackQuery):
    data = load_data()
    done = [o for o in data["orders"] if o["status"] == "done"]
    not_done = [o for o in data["orders"] if o["status"] in ("pending", "rejected")]
    text = (
        f"📊 <b>Umumiy Statistika (@bekuzff):</b>\n\n"
        f"✅ Bajarilgan (tushgan): <b>{len(done)} ta</b>\n"
        f"⏳/❌ Tushmagan: <b>{len(not_done)} ta</b>\n"
        f"🛡 Himoyadagi guruhlar: <b>{len(data.get('managed_groups', {}))} ta</b>\n"
        f"👥 Jami foydalanuvchilar: <b>{len(data.get('users', []))} ta</b>\n\n"
        f"<b>Oxirgi 5 ta bajarilgan buyurtma:</b>\n"
    )
    for o in done[-5:]:
        text += f"• #{o['order_id']} | {o['username']} | {o['pkg_name']}\n"
    await call.message.answer(text, parse_mode="HTML")
    await call.answer()

@router.callback_query(F.data == "adm_set_group")
async def adm_set_group_info(call: CallbackQuery, state: FSMContext):
    await state.set_state(AdminState.waiting_group_username)
    await call.message.answer(
        "📌 Botni guruhga admin qilib qo'shing va guruhning **username**'ini yuboring\n"
        "(masalan: `@bekuz_otziv`):",
        parse_mode="Markdown"
    )
    await call.answer()

@router.message(AdminState.waiting_group_username)
async def adm_save_group_username(message: Message, state: FSMContext):
    if not message.text or len(message.text.strip()) < 4:
        await message.answer("❗️ Iltimos, guruh username'ini to'g'ri kiriting:")
        return

    group_uname = normalize_username(message.text)
    try:
        chat = await bot.get_chat(group_uname)
        me = await bot.get_me()
        member = await bot.get_chat_member(chat.id, me.id)
        if member.status not in ["administrator", "creator"]:
            await message.answer(f"❗️ Bot {group_uname} guruhida hali admin emas. Avval admin qiling.")
            return

        data = load_data()
        data["report_group"] = group_uname
        save_data(data)
        await state.clear()
        await message.answer(
            f"✅ Hisobot guruhi ulandi: `{group_uname}`",
            parse_mode="Markdown",
            reply_markup=main_menu(message.from_user.id)
        )
    except Exception:
        await message.answer(f"❗️ `{group_uname}` guruhi topilmadi yoki bot unga qo'shilmagan.", parse_mode="Markdown")

@router.callback_query(F.data == "adm_broadcast")
async def adm_broadcast_start(call: CallbackQuery, state: FSMContext):
    await state.set_state(AdminState.waiting_broadcast)
    cancel_kb = ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="🔙 Bekor qilish")]], resize_keyboard=True)
    await call.message.answer("📣 Barcha foydalanuvchilarga yubormoqchi bo'lgan xabaringizni yozing yoki rasm yuboring:", reply_markup=cancel_kb)
    await call.answer()

@router.message(AdminState.waiting_broadcast, F.text == "🔙 Bekor qilish")
async def adm_broadcast_cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("❌ Xabar tarqatish bekor qilindi.", reply_markup=main_menu(message.from_user.id))

@router.message(AdminState.waiting_broadcast)
async def adm_broadcast_send(message: Message, state: FSMContext):
    data = load_data()
    users = data.get("users", [])
    sent, failed = 0, 0
    for uid in users:
        try:
            await message.copy_to(uid)
            sent += 1
        except Exception:
            failed += 1
    await state.clear()
    await message.answer(
        f"✅ Xabar tarqatish yakunlandi!\n📤 Yuborildi: <b>{sent} ta</b>\n❌ Yetib bormadi: <b>{failed} ta</b>",
        parse_mode="HTML",
        reply_markup=main_menu(message.from_user.id)
    )

@router.callback_query(F.data == "adm_edit_help")
async def adm_edit_help_start(call: CallbackQuery, state: FSMContext):
    await state.set_state(AdminState.waiting_help_text)
    await call.message.answer("📝 'ℹ️ Yordam' tugmasi bosilganda chiqadigan yangi matnni yuboring:")
    await call.answer()

@router.message(AdminState.waiting_help_text)
async def adm_edit_help_save(message: Message, state: FSMContext):
    data = load_data()
    data["help_text"] = message.text
    save_data(data)
    await state.clear()
    await message.answer("✅ Yordam bo'limi matni yangilandi!", reply_markup=main_menu(message.from_user.id))

# ================= GURUH MODERATORI (BARCHA ULANGAN GURUHLAR UCHUN) =================
@router.message(F.chat.type.in_({"group", "supergroup"}))
async def group_moderator_handler(message: Message):
    if not message.from_user or message.from_user.id == ADMIN_ID:
        return

    data = load_data()
    global_guard = data.get("group_guard", {})
    if not global_guard.get("enabled", True):
        return

    chat_id_str = str(message.chat.id)
    grp_cfg = data.get("managed_groups", {}).get(chat_id_str)

    if not grp_cfg:
        owner_id = ADMIN_ID
        try:
            admins = await bot.get_chat_administrators(message.chat.id)
            for adm in admins:
                if adm.status == "creator":
                    owner_id = adm.user.id
                    break
        except Exception:
            pass
        grp_cfg = {
            "title": message.chat.title or "Guruh",
            "owner_id": owner_id,
            "anti_swear": True,
            "anti_ads": True,
            "mute_minutes": global_guard.get("mute_minutes", 10),
            "activated_notified": True
        }
        data["managed_groups"][chat_id_str] = grp_cfg
        save_data(data)

    # Guruh egasi (botni qo'shgan odam) majburiy obunani tasdiqlagan va kanallarda bor bo'lishi SHART!
    owner_id = grp_cfg.get("owner_id", ADMIN_ID)
    if not await is_user_fully_subscribed(owner_id):
        return

    # Guruh adminlari va egasiga tegilmaydi
    try:
        member = await bot.get_chat_member(message.chat.id, message.from_user.id)
        if member.status in ["administrator", "creator"]:
            return
    except Exception:
        pass

    text_content = (message.text or message.caption or "").lower()
    violation_reason = None

    # 1. Reklama / Havola / Forward tekshiruvi
    if grp_cfg.get("anti_ads", True) and global_guard.get("anti_ads", True):
        if message.forward_from_chat or message.forward_from:
            violation_reason = "reklama (forward xabar)"
        elif text_content and AD_REGEX.search(text_content):
            violation_reason = "reklama yoki havola"
        elif message.entities or message.caption_entities:
            ents = (message.entities or []) + (message.caption_entities or [])
            for e in ents:
                if e.type in ["url", "text_link", "mention"]:
                    violation_reason = "reklama yoki havola"
                    break

    # 2. XXX (kamida 3 ta x) va Haqoratli / So'kinish so'zlar tekshiruvi
    if not violation_reason and grp_cfg.get("anti_swear", True) and global_guard.get("anti_swear", True) and text_content:
        if XXX_REGEX.search(text_content):
            violation_reason = "taqiqlangan belgi (xxx)"
        else:
            bad_words = global_guard.get("bad_words", [])
            tokens = re.findall(r"[a-zA-Zа-яА-ЯёЁo'g'O'G']+", text_content)
            for bw in bad_words:
                bw_low = bw.lower()
                if bw_low in tokens or (len(bw_low) >= 4 and bw_low in text_content):
                    violation_reason = "haqoratli / yomon so'z"
                    break

    if violation_reason:
        try:
            await message.delete()
        except Exception as e:
            print(f"Xabarni o'chirishda xatolik: {e}")

        mute_mins = grp_cfg.get("mute_minutes", 10)
        muted_ok = False
        if mute_mins > 0 and message.chat.type == "supergroup":
            try:
                until_dt = datetime.now(timezone.utc) + timedelta(minutes=mute_mins)
                await bot.restrict_chat_member(
                    chat_id=message.chat.id,
                    user_id=message.from_user.id,
                    permissions=ChatPermissions(can_send_messages=False),
                    until_date=until_dt
                )
                muted_ok = True
            except Exception as e:
                print(f"Vaqtinchalik bloklashda xatolik: {e}")

        try:
            user_mention = message.from_user.mention_html()
            mute_txt = f" va <b>{mute_mins} daqiqaga</b> vaqtinchalik bloklandi!" if muted_ok else "!"
            warn_msg = await message.answer(
                f"🚫 {user_mention}, guruhda <b>{violation_reason}</b> yuborish taqiqlangan! Xabaringiz o'chirildi{mute_txt}",
                parse_mode="HTML"
            )
            await asyncio.sleep(7)
            await warn_msg.delete()
        except Exception:
            pass

async def main():
    dp.include_router(router)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
