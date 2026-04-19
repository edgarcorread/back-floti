from telebot import TeleBot, types
from bot_app.services.user_service import UserService


def register_handlers(bot: TeleBot):

    # ⚠️ Este handler debe estar PRIMERO
    @bot.message_handler(content_types=['contact'])
    def handle_contact(message):
        from bot_app.database import supabase

        telegram_id = message.from_user.id
        raw_phone = message.contact.phone_number  # llega como +573001234567

        # Buscar conductor por número de celular en Supabase
        result = supabase.table('users') \
            .select('*') \
            .eq('phone_number', raw_phone) \
            .execute()

        if result.data and len(result.data) > 0:
            user_data = result.data[0]

            # Llenar telegram_id automáticamente — phone_number NO se toca
            supabase.table('users') \
                .update({'telegram_id': telegram_id}) \
                .eq('id', user_data['id']) \
                .execute()

            bot.send_message(
                telegram_id,
                f"✅ ¡Vinculado correctamente! Bienvenido, {user_data['full_name']}.",
                reply_markup=types.ReplyKeyboardRemove()
            )
            show_main_menu(bot, telegram_id)
        else:
            bot.send_message(
                telegram_id,
                f"❌ Tu número *{raw_phone}* no está registrado en el sistema.\n\n"
                f"📋 Tu ID de Telegram es: `{telegram_id}`\n\n"
                f"Compártelo con tu administrador para que te registre.",
                reply_markup=types.ReplyKeyboardRemove(),
                parse_mode="Markdown"
            )

    @bot.message_handler(commands=['start'])
    @bot.message_handler(func=lambda m: m.text == "🔄 Menú Principal")
    def handle_start(message):
        chat_id = message.from_user.id
        user = UserService.get_by_telegram_id(chat_id)
        if not user:
            markup = types.ReplyKeyboardMarkup(one_time_keyboard=True, resize_keyboard=True)
            markup.add(types.KeyboardButton("📱 Compartir mi número", request_contact=True))
            bot.send_message(
                chat_id,
                "👋 Bienvenido! Para vincularte al sistema, comparte tu número de celular:",
                reply_markup=markup
            )
        else:
            show_main_menu(bot, chat_id)

    @bot.message_handler(commands=['salir'])
    @bot.message_handler(func=lambda m: m.text == "❌ Salir")
    def handle_exit(message):
        chat_id = message.from_user.id

        from bot_app.handlers.flow_route import clear_state as clear_route
        from bot_app.handlers.flow_fuel import clear_state as clear_fuel

        clear_route(chat_id)
        clear_fuel(chat_id)

        bot.reply_to(message, "🔄 Operación cancelada.")
        show_main_menu(bot, chat_id)

    @bot.message_handler(commands=['mi_id'])
    @bot.message_handler(func=lambda m: m.text == "🆔 Ver mi ID")
    def handle_my_id(message):
        bot.reply_to(message, f"🆔 Tu ID: `{message.from_user.id}`", parse_mode="Markdown")

    @bot.message_handler(func=lambda m: m.text == "🧾 Mis Reportes")
    def handle_my_reports(message):
        chat_id = message.from_user.id
        from bot_app.database import supabase

        user_res = supabase.table("users").select("id").eq("telegram_id", chat_id).execute()
        if not user_res.data:
            bot.reply_to(message, "❌ Usuario no encontrado.")
            return

        driver_id = user_res.data[0]['id']

        res = supabase.table("route_records")\
            .select("activity_type, odometer, recorded_at, vehicles(plate)")\
            .eq("driver_id", driver_id)\
            .order("recorded_at", desc=True)\
            .limit(5).execute()

        if not res.data:
            bot.reply_to(message, "📅 No tienes registros recientes.")
            return

        report = "📅 **Tus últimos 5 registros:**\n\n"
        for r in res.data:
            date_str = r['recorded_at'][:10]
            type_str = "🚀 Inicio" if r['activity_type'] == 'start' else "🏁 Fin"
            report += f"• {date_str} | {r['vehicles']['plate']} | {type_str} | {r['odometer']} km\n"

        bot.reply_to(message, report, parse_mode="Markdown")
        show_main_menu(bot, chat_id, "¿Deseas realizar otra acción?")

    @bot.message_handler(func=lambda m: m.text == "🧾 Documentación")
    def handle_docs_trigger(message):
        from bot_app.handlers.flow_docs import start_doc_flow
        start_doc_flow(bot, message.chat.id)


def show_main_menu(bot, chat_id, welcome_text=None):
    from bot_app.database import supabase
    from bot_app.services.user_service import UserService

    user = UserService.get_by_telegram_id(chat_id)
    if not user:
        markup = types.ReplyKeyboardMarkup(one_time_keyboard=True, resize_keyboard=True)
        markup.add(types.KeyboardButton("📱 Compartir mi número", request_contact=True))
        bot.send_message(
            chat_id,
            "❌ No estás vinculado aún. Comparte tu número para vincularte:",
            reply_markup=markup
        )
        return

    last_rec = supabase.table("route_records")\
        .select("activity_type, vehicle_id")\
        .eq("driver_id", user.id)\
        .order("recorded_at", desc=True)\
        .limit(1).execute()

    in_route = False
    if last_rec.data and last_rec.data[0]['activity_type'] == 'start':
        in_route = True

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)

    if in_route:
        markup.row('🏁 Registrar finalización de recorrido')
    else:
        markup.row('🚀 Registrar inicio de recorrido')

    markup.row('⛽ Registrar tanqueada')
    markup.row('🧾 Documentación')
    markup.row('🧾 Mis Reportes')
    markup.row('🆔 Ver mi ID')
    markup.row('🔄 Menú Principal')

    if not welcome_text:
        welcome_text = f"👋 Hola {user.full_name}, ¿qué vamos a registrar hoy?"

    bot.send_message(chat_id, welcome_text, reply_markup=markup)