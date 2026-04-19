from telebot import TeleBot, types
from bot_app.services.vehicle_service import VehicleService
from bot_app.services.ocr_service import OCRService
from bot_app.services.storage_service import StorageService
from bot_app.services.maintenance_service import MaintenanceService
from bot_app.database import supabase
from datetime import datetime

route_states = {}

def clear_state(chat_id):
    if chat_id in route_states:
        del route_states[chat_id]

def register_handlers(bot: TeleBot):
    
    @bot.message_handler(func=lambda m: m.text in ['🚀 Registrar inicio de recorrido', '🏁 Registrar finalización de recorrido'])
    def start_route_flow(message):
        chat_id = message.chat.id
        tipo = 'start' if 'inicio' in message.text else 'end'
        
        # 1. Get Driver User (incluye company_id)
        user_res = supabase.table("users").select("id, full_name, company_id").eq("telegram_id", chat_id).execute()
        if not user_res.data:
            bot.reply_to(message, "❌ Usuario no registrado. Usa /start para vincular tu cuenta.")
            return
        
        driver_id = user_res.data[0]['id']
        full_name = user_res.data[0]['full_name']
        company_id = user_res.data[0]['company_id']

        # 2. Get Assigned Vehicles
        assigned_vehicles = VehicleService.get_for_driver(driver_id)
        
        if not assigned_vehicles:
            bot.reply_to(message, f"❌ No se encontró una placa asignada para '{full_name}'.\n\nContacta al administrador para que te asigne una placa en el panel.")
            return

        # 3. Handle selection
        if len(assigned_vehicles) == 1:
            vehicle = assigned_vehicles[0]
            if tipo == 'start':
                from bot_app.handlers.flow_verification import start_verification_flow
                bot.send_message(chat_id, f"📋 Iniciando encuesta preoperacional para la placa {vehicle.plate}...")
                start_verification_flow(bot, chat_id, str(vehicle.id), str(driver_id), company_id)
            else:
                route_states[chat_id] = {"step": "waiting_photo", "type": tipo, "vehicle": vehicle, "company_id": company_id}
                bot.reply_to(message, f"🚗 Vehículo detectado: {vehicle.plate}\n📸 Envía foto del odómetro para el {tipo} de recorrido.", reply_markup=types.ReplyKeyboardRemove())
        else:
            markup = types.ReplyKeyboardMarkup(one_time_keyboard=True, resize_keyboard=True)
            for v in assigned_vehicles:
                markup.add(f"{v.plate} - {v.brand}")
            markup.add("↩️ Menú Principal")
                
            route_states[chat_id] = {"step": "select_vehicle", "type": tipo, "company_id": company_id}
            bot.reply_to(message, "🚗 Selecciona el vehículo:", reply_markup=markup)

    @bot.message_handler(func=lambda m: route_states.get(m.chat.id, {}).get("step") == "select_vehicle")
    def handle_vehicle_selection(message):
        chat_id = message.chat.id
        plate = message.text.split(" - ")[0].strip()
        vehicle = VehicleService.get_by_plate(plate)
        
        if not vehicle:
            bot.reply_to(message, "❌ Vehículo no válido.")
            return
            
        state = route_states[chat_id]
        state["vehicle"] = vehicle
        company_id = state["company_id"]
        
        if state["type"] == 'start':
            from bot_app.handlers.flow_verification import start_verification_flow
            user_res = supabase.table("users").select("id").eq("telegram_id", chat_id).execute()
            driver_id = user_res.data[0]['id']
            
            bot.send_message(chat_id, f"📋 Iniciando encuesta preoperacional para la placa {vehicle.plate}...")
            start_verification_flow(bot, chat_id, str(vehicle.id), str(driver_id), company_id)
            del route_states[chat_id]
        else:
            state["step"] = "waiting_photo"
            bot.reply_to(message, f"📸 Envía foto del odómetro para el FIN de recorrido ({plate})", reply_markup=types.ReplyKeyboardRemove())

    @bot.message_handler(content_types=['photo'], func=lambda m: route_states.get(m.chat.id, {}).get("step") == "waiting_photo")
    def handle_route_photo(message):
        chat_id = message.chat.id
        state = route_states[chat_id]
        vehicle = state["vehicle"]
        
        bot.reply_to(message, "🔄 Leyendo odómetro...")
        
        try:
            file_id = message.photo[-1].file_id
            file_info = bot.get_file(file_id)
            downloaded_file = bot.download_file(file_info.file_path)
            
            ocr_data = OCRService.extract_odometer(downloaded_file)
            mileage = ocr_data.get('kilometraje')
            
            if not mileage:
                bot.reply_to(message, "⚠️ No pude leer el kilometraje. Escríbelo manualmente:")
                state["step"] = "waiting_manual_km"
                state["photo_bytes"] = downloaded_file
                return

            if mileage < vehicle.current_odometer:
                bot.reply_to(message, f"⚠️ Inconsistencia detectada: El kilometraje leído ({mileage}) es menor al actual registrado ({vehicle.current_odometer}).\n\nPor favor revisa y vuelve a subir la foto.")
                return

            state["temp_mileage"] = mileage
            state["photo_bytes"] = downloaded_file
            
            markup = types.InlineKeyboardMarkup()
            markup.add(
                types.InlineKeyboardButton("✅ Sí, es correcto", callback_data="route_conf_yes"),
                types.InlineKeyboardButton("❌ No, editar", callback_data="route_conf_no")
            )
            
            bot.reply_to(message, f"👀 Leí: **{mileage} km**.\n¿Es correcto?", reply_markup=markup, parse_mode="Markdown")

        except Exception as e:
            print(f"Error route: {e}")
            bot.reply_to(message, "❌ Error procesando foto.")

    @bot.callback_query_handler(func=lambda call: call.data.startswith('route_conf_'))
    def handle_route_confirmation(call):
        chat_id = call.message.chat.id
        action = call.data.split('_')[-1]
        
        if chat_id not in route_states:
            bot.answer_callback_query(call.id, "❌ Sesión expirada.")
            return

        state = route_states[chat_id]
        
        if action == "yes":
            bot.answer_callback_query(call.id, "✅ Confirmado")
            bot.edit_message_reply_markup(chat_id, call.message.message_id, reply_markup=None)
            mileage = state.get("temp_mileage")
            photo_bytes = state.get("photo_bytes")
            _finalize_route_record(bot, call.message, chat_id, mileage, photo_bytes)
            
        elif action == "no":
            bot.answer_callback_query(call.id, "✏️ Editar")
            bot.edit_message_reply_markup(chat_id, call.message.message_id, reply_markup=None)
            state["step"] = "waiting_manual_km"
            bot.send_message(chat_id, "🔢 Por favor, escribe el kilometraje correcto (solo números):")

    @bot.message_handler(func=lambda m: route_states.get(m.chat.id, {}).get("step") == "waiting_manual_km")
    def handle_manual_km(message):
        chat_id = message.chat.id
        try:
            mileage = int(message.text.strip())
            state = route_states[chat_id]
            vehicle = state["vehicle"]
            if mileage < vehicle.current_odometer:
                bot.reply_to(message, f"❌ El kilometraje ({mileage}) no puede ser menor al actual ({vehicle.current_odometer}). Intenta de nuevo.")
                return

            photo_bytes = route_states[chat_id].get("photo_bytes")
            _finalize_route_record(bot, message, chat_id, mileage, photo_bytes)
        except ValueError:
            bot.reply_to(message, "❌ Por favor envía solo el número (ej: 125000)")

def _finalize_route_record(bot, message, chat_id, mileage, photo_bytes):
    state = route_states[chat_id]
    vehicle = state["vehicle"]
    activity_type = state["type"]
    company_id = state["company_id"]  # ← tomado del estado
    
    filename = f"route_{activity_type}_{vehicle.plate}_{int(datetime.now().timestamp())}.jpg"
    photo_url = StorageService.upload_photo(photo_bytes, filename, folder="route_photos")
    
    user_res = supabase.table("users").select("id").eq("telegram_id", chat_id).execute()
    driver_id = user_res.data[0]['id']
    
    data = {
        "company_id": company_id,  # ← propagado
        "driver_id": str(driver_id),
        "vehicle_id": str(vehicle.id),
        "activity_type": activity_type,
        "odometer": mileage,
        "photo_url": photo_url
    }
    supabase.table("route_records").insert(data).execute()
    
    supabase.table("vehicles").update({"current_odometer": mileage}).eq("id", str(vehicle.id)).execute()
    
    if activity_type == 'end':
        MaintenanceService.check_and_generate_alerts(str(vehicle.id), mileage)
    
    bot.reply_to(message, f"✅ Recorrido {activity_type.upper()} registrado.\nKm: {mileage}")
    
    from bot_app.handlers.commands import show_main_menu
    show_main_menu(bot, chat_id, "✅ Registro completado.\n\n¿Qué te gustaría hacer ahora?")
    
    del route_states[chat_id]