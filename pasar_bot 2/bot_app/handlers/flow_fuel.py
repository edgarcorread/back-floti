from telebot import TeleBot, types
from bot_app.services.vehicle_service import VehicleService
from bot_app.services.ocr_service import OCRService
from bot_app.services.storage_service import StorageService
from bot_app.database import supabase
from datetime import datetime

# Simple in-memory state for MVP (ideal: Redis)
fuel_states = {}

def clear_state(chat_id):
    if chat_id in fuel_states:
        del fuel_states[chat_id]

def register_handlers(bot: TeleBot):
    
    @bot.message_handler(func=lambda m: m.text == '⛽ Registrar tanqueada')
    def start_fuel_flow(message):
        chat_id = message.chat.id
        fuel_states[chat_id] = {"step": "waiting_photo"}
        
        bot.reply_to(message, "📸 Por favor envía la foto de la factura de la tanqueada.", 
                     reply_markup=types.ReplyKeyboardRemove())

    @bot.message_handler(content_types=['photo'], func=lambda m: fuel_states.get(m.chat.id, {}).get("step") == "waiting_photo")
    def handle_fuel_photo(message):
        chat_id = message.chat.id
        
        bot.reply_to(message, "🔄 Analizando factura con IA... (esto puede tardar unos segundos)")
        
        try:
            # Get Photo
            file_id = message.photo[-1].file_id
            file_info = bot.get_file(file_id)
            downloaded_file = bot.download_file(file_info.file_path)
            
            # 1. Get Driver Info
            user_res = supabase.table("users").select("*").eq("telegram_id", chat_id).execute()
            if not user_res.data:
                 bot.reply_to(message, "❌ Usuario no registrado. Usa /start primero.")
                 return
            
            driver_data = user_res.data[0]
            driver_id = driver_data['id']

            # 2. Get Assigned Vehicle
            assigned_vehicles = VehicleService.get_for_driver(driver_id)
            if not assigned_vehicles:
                bot.reply_to(message, "⚠️ No tienes ningún vehículo asignado. Por favor contacta al administrador.")
                return
            
            # Use the first active vehicle assigned
            vehicle = assigned_vehicles[0]
            placa = vehicle.plate

            # 3. OCR Analysis (Now without needing plate)
            ocr_data = OCRService.extract_fuel_info(downloaded_file)
            
            # Validation: Logic consistency
            ocr_km = ocr_data.get('kilometraje')
            if ocr_km and ocr_km < vehicle.current_odometer:
                 bot.reply_to(message, f"⚠️ Inconsistencia detectada: El kilometraje leído ({ocr_km}) es menor al actual registrado ({vehicle.current_odometer}).\n\nPor favor revisa y vuelve a subir la foto.")
                 return
            
            # 4. Save Temp Data
            fuel_states[chat_id]["temp_data"] = {
                 "driver_id": str(driver_id),
                 "vehicle_id": str(vehicle.id),
                 "gallons": ocr_data.get('combustible_galones') or 0,
                 "cost_total": ocr_data.get('costo_total') or 0,
                 "price_per_gallon": ocr_data.get('valor_galon') or 0,
                 "mileage": ocr_data.get('kilometraje') or 0,
                 "station_name": ocr_data.get('lugar') or "Unknown",
                 "photo_bytes": downloaded_file,
                 "placa": placa
            }
            
            # Confirmation
            temp = fuel_states[chat_id]["temp_data"]
            msg_text = (f"👀 **Confirma los datos:**\n\n"
                   f"🚗 Placa: `{placa}`\n"
                   f"⛽ Galones: {temp['gallons']}\n"
                   f"💰 Costo: ${temp['cost_total']}\n"
                   f"📍 Lugar: {temp['station_name']}\n"
                   f"📟 Km: {temp['mileage']}\n\n"
                   "¿Es correcto?")
            
            markup = types.InlineKeyboardMarkup()
            markup.add(
                types.InlineKeyboardButton("✅ Sí, guardar", callback_data="fuel_conf_yes"),
                types.InlineKeyboardButton("❌ No, editar", callback_data="fuel_conf_no")
            )
            
            bot.reply_to(message, msg_text, reply_markup=markup, parse_mode="Markdown")
            
        except Exception as e:
            print(f"Error in fuel flow: {e}")
            bot.reply_to(message, "❌ Ocurrió un error procesando la tanqueada. Intenta de nuevo.")

    @bot.callback_query_handler(func=lambda call: call.data.startswith('fuel_conf_'))
    def handle_fuel_confirmation(call):
        chat_id = call.message.chat.id
        action = call.data.split('_')[-1]
        
        if chat_id not in fuel_states:
            bot.answer_callback_query(call.id, "❌ Sesión expirada.")
            return

        state = fuel_states[chat_id]
        
        if action == "yes":
            bot.answer_callback_query(call.id, "✅ Guardando...")
            bot.edit_message_reply_markup(chat_id, call.message.message_id, reply_markup=None)
            _finalize_fuel_record(bot, call.message, chat_id)
            
        elif action == "no":
            bot.answer_callback_query(call.id, "✏️ Editar")
            bot.edit_message_reply_markup(chat_id, call.message.message_id, reply_markup=None)
            
            state["step"] = "waiting_manual_cost"
            bot.send_message(chat_id, "💰 Por favor escribe el **COSTO TOTAL** de la tanqueada (ej: 50000):", parse_mode="Markdown")

    @bot.message_handler(func=lambda m: fuel_states.get(m.chat.id, {}).get("step") == "waiting_manual_cost")
    def handle_manual_fuel_cost(message):
        chat_id = message.chat.id
        try:
            cost = float(message.text.replace(',', '').replace('.', '').strip()) # Simple cleanup
            fuel_states[chat_id]["temp_data"]["cost_total"] = cost
            
            # Recalculate gallons if price exists, otherwise ask? For MVP, just update cost.
            # Ideally we might loop to ask mileage too, but user asked for "pon el numero correcto". 
            # Often cost is the main error.
            
            _finalize_fuel_record(bot, message, chat_id)
            
        except ValueError:
            bot.reply_to(message, "❌ Por favor envía un valor numérico válido.")

def _finalize_fuel_record(bot, message, chat_id):
    data = fuel_states[chat_id]["temp_data"]
    
    # Upload Photo
    filename = f"fuel_{data['placa']}_{int(datetime.now().timestamp())}.jpg"
    photo_url = StorageService.upload_photo(data['photo_bytes'], filename, folder="fuel_receipts")
    
    # Save Record
    fuel_record = {
        "driver_id": data['driver_id'],
        "vehicle_id": data['vehicle_id'],
        "gallons": data['gallons'],
        "cost_total": data['cost_total'],
        "price_per_gallon": data['price_per_gallon'],
        "mileage": data['mileage'],
        "station_name": data['station_name'],
        "photo_url": photo_url
    }
    
    supabase.table("fuel_records").insert(fuel_record).execute()
    
    # Update Vehicle Odometer
    if fuel_record['mileage'] > 0:
        supabase.table("vehicles").update({"current_odometer": fuel_record['mileage']}).eq("id", data['vehicle_id']).execute()
    
    # Response
    msg = (f"✅ **Tanqueada Registrada**\n\n"
           f"🚗 Placa: `{data['placa']}`\n"
           f"⛽ Galones: {fuel_record['gallons']}\n"
           f"💰 Costo: ${fuel_record['cost_total']}\n"
           f"📍 Lugar: {fuel_record['station_name']}\n"
           f"📟 Km: `{fuel_record['mileage']}`\n\n"
           f"_[Foto guardada]_")
    
    bot.reply_to(message, msg, parse_mode="Markdown")
    
    # Clear state
    if chat_id in fuel_states: del fuel_states[chat_id]
    
    # Back to menu
    from bot_app.handlers.commands import show_main_menu
    show_main_menu(bot, chat_id, "¿Qué te gustaría hacer ahora?")
