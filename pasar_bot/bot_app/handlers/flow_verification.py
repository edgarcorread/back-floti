from telebot import TeleBot, types
from bot_app.database import supabase
from bot_app.services.vehicle_service import VehicleService

verification_states = {}

PREGUNTAS_VERIFICACION = [
    'Nivel de aceite del motor y ausencia de fugas visibles',
    'Funcionamiento normal del motor (sin ruidos, vibraciones o pérdida de potencia)',
    'Nivel de refrigerante y ausencia de fugas visibles',
    'Funcionamiento normal del vehículo (sin apagados, fallos o tirones)',
    'Encendido normal del vehículo',
    'Tablero sin alarmas o testigos encendidos',
    'Cambios suaves, sin ruidos ni dificultad al engranar',
    'Tracción y cardán en buen funcionamiento (si aplica 4x4)',
    'Nivel líquido de frenos',
    'Freno de servicio (pedal) y de emergencia',
    'Dirección estable, sin juego excesivo ni ruidos',
    'Vehículo estable, sin vibraciones o golpes en la marcha',
    'Neumáticos en buen estado (presión, labrado, sin daños)',
    'Estado de carrocería general (acoples, abolladuras, rayones)',
    'Luces, direccionales y señalización operativas',
    'Cinturón de seguridad y kit de carretera completos y operativos',
    'Comentarios adicionales (si no hay, escribe "No"):'
]

def register_handlers(bot: TeleBot):
    pass

def start_verification_flow(bot, chat_id, vehicle_id, driver_id, company_id):
    """External entry point to start verification."""
    verification_states[chat_id] = {
        "vehicle_id": vehicle_id,
        "driver_id": driver_id,
        "company_id": company_id,  # ← guardado en el estado
        "step": "waiting_general_ok",
        "answers": []
    }
    
    markup = types.ReplyKeyboardMarkup(one_time_keyboard=True, resize_keyboard=True)
    markup.add("✅ TODO ESTÁ BIEN", "❌ HAY UN PROBLEMA")
    markup.add("↩️ Menú Principal")
    bot.send_message(chat_id, "🧾 Preoperacional: ¿El vehículo se encuentra en óptimas condiciones?", reply_markup=markup)

def _handle_answer(bot, message):
    chat_id = message.chat.id
    if chat_id not in verification_states:
        return
        
    text = message.text
    if text == "↩️ Menú Principal":
        del verification_states[chat_id]
        from bot_app.handlers.commands import show_main_menu
        show_main_menu(bot, chat_id)
        return

    state = verification_states[chat_id]
    step = state.get("step")

    if step == "waiting_general_ok":
        if text == "✅ TODO ESTÁ BIEN":
            state["answers"] = [{"question": q, "answer": "BIEN"} for q in PREGUNTAS_VERIFICACION[:16]]
            state["comments"] = "Sin observaciones. Todo en orden."
            _finish_verification(bot, chat_id)
        elif text == "❌ HAY UN PROBLEMA":
            state["step"] = "waiting_issue_description"
            bot.send_message(chat_id, "📝 Por favor, describe en detalle qué problema presenta el vehículo:", reply_markup=types.ReplyKeyboardRemove())
        else:
            bot.reply_to(message, "⚠️ Por favor selecciona una opción usando los botones.")
            
    elif step == "waiting_issue_description":
        description = text
        bot.send_message(chat_id, "🔄 Analizando el reporte con IA...")
        
        try:
            from bot_app.services.ai_service import AIService
            ai = AIService(bot)
            failed_indices = ai.classify_preoperacional_issue(description, PREGUNTAS_VERIFICACION[:16])
            
            for i, q in enumerate(PREGUNTAS_VERIFICACION[:16]):
                answer = "MAL" if i in failed_indices else "BIEN"
                state["answers"].append({"question": q, "answer": answer})
                
            state["comments"] = description
            _finish_verification(bot, chat_id)
        except Exception as e:
            print(f"Error procesando reporte preoperacional: {e}")
            bot.reply_to(message, "❌ Hubo un error procesando tu reporte. Por favor contacta al administrador.")
            del verification_states[chat_id]

def _finish_verification(bot, chat_id):
    state = verification_states[chat_id]
    company_id = state["company_id"]  # ← tomado del estado

    # Save verification
    ver_data = {
        "company_id": company_id,  # ← propagado
        "driver_id": state["driver_id"],
        "vehicle_id": state["vehicle_id"],
        "passed": all(a["answer"] == "BIEN" for a in state["answers"]),
        "comments": state.get("comments", "Sin comentarios")
    }
    res = supabase.table("verifications").insert(ver_data).execute()
    ver_id = res.data[0]['id']
    
    # Save verification details
    details = []
    for item in state["answers"]:
        details.append({
            "company_id": company_id,  # ← propagado
            "verification_id": ver_id,
            "question_text": item["question"],
            "answer": item["answer"]
        })
    supabase.table("verification_details").insert(details).execute()
    
    bot.send_message(
        chat_id,
        "✅ Preoperacional registrado.\n📸 Ahora enviá la foto del odómetro para iniciar el recorrido.",
        reply_markup=types.ReplyKeyboardRemove()
    )
    
    # Transition to route flow (waiting for photo)
    from bot_app.handlers.flow_route import route_states
    vehicle = VehicleService.get_by_id(state["vehicle_id"])
    route_states[chat_id] = {
        "step": "waiting_photo",
        "type": "start",
        "vehicle": vehicle,
        "company_id": company_id  # ← propagado al siguiente flujo
    }
    
    del verification_states[chat_id]

def register_verification_handlers(bot: TeleBot):
    @bot.message_handler(func=lambda m: m.chat.id in verification_states)
    def handle_verif_step(message):
        _handle_answer(bot, message)