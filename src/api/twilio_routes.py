from fastapi import APIRouter, Form, Response
from twilio.twiml.voice_response import VoiceResponse, Gather
from typing import Optional
import uuid

from src.agents.voice_agent import VoiceAgent
from src.integrations.speech_service import speech_service


router = APIRouter()

# Almacenamiento de sesiones activas de llamadas
call_sessions = {}


@router.post("/voice/incoming")
async def handle_incoming_call(
    CallSid: str = Form(...),
    From: str = Form(...),
    To: str = Form(...)
):
    """
    Webhook que recibe llamadas entrantes de Twilio
    """
    print(f"📞 Nueva llamada: {CallSid} desde {From}")
    
    # Crear nueva sesión de agente
    call_sessions[CallSid] = VoiceAgent(call_id=CallSid, phone_number=From)
    
    # Crear respuesta TwiML
    response = VoiceResponse()
    
    # Mensaje de bienvenida
    response.say(
        "Hola, soy tu asistente virtual. Puedo ayudarte con horarios, estado de pedidos y agendar citas. ¿En qué puedo ayudarte?",
        voice='Polly.Mia',
        language='es-MX'
    )
    
    # Configurar reconocimiento de voz
    gather = Gather(
        input='speech',
        action='/api/v1/voice/process',
        method='POST',
        language='es-MX',
        speech_timeout='auto',
        timeout=5
    )
    
    response.append(gather)
    
    return Response(content=str(response), media_type="application/xml")


@router.post("/voice/process")
async def process_speech(
    CallSid: str = Form(...),
    RecordingUrl: Optional[str] = Form(None),
    SpeechResult: Optional[str] = Form(None)
):
    """
    Procesa la respuesta del usuario (voz transcrita por Twilio)
    """
    print(f"🎤 Procesando respuesta de llamada: {CallSid}")
    
    # Obtener el texto del usuario
    user_input = SpeechResult or "No entendí"
    print(f"Usuario dijo: {user_input}")
    
    # Obtener o crear agente
    if CallSid not in call_sessions:
        call_sessions[CallSid] = VoiceAgent(call_id=CallSid, phone_number="unknown")
    
    agent = call_sessions[CallSid]
    
    # Procesar con el agente
    result = agent.process_user_input(user_input)
    
    # Crear respuesta TwiML
    response = VoiceResponse()
    
    # Responder al usuario
    response.say(
        result["response"],
        voice='Polly.Mia',
        language='es-MX'
    )
    
    # Decidir qué hacer después
    if result["should_transfer"]:
        # Transferir a humano
        response.say(
            "Te estoy transfiriendo con un asesor.",
            voice='Polly.Mia',
            language='es-MX'
        )
        # Aquí iría la lógica de transferencia real
        response.hangup()
        agent.end_call(transferred=True)
        del call_sessions[CallSid]
        
    elif result["should_end"]:
        # Finalizar llamada
        response.say(
            "Gracias por comunicarte. Hasta luego.",
            voice='Polly.Mia',
            language='es-MX'
        )
        response.hangup()
        agent.end_call(transferred=False)
        del call_sessions[CallSid]
        
    else:
        # Continuar conversación
        gather = Gather(
            input='speech',
            action='/api/v1/voice/process',
            method='POST',
            language='es-MX',
            speech_timeout='auto',
            timeout=5
        )
        response.append(gather)
    
    return Response(content=str(response), media_type="application/xml")


@router.post("/voice/reminder")
async def reminder_call(
    CallSid: str = Form(...),
    cita_id: str = Form(...),
    fecha: str = Form(...),
    horario: str = Form(...)
):
    """
    Webhook para llamadas de recordatorio salientes
    """
    print(f"📞 Recordatorio iniciado: {CallSid} para cita {cita_id}")
    
    # Crear respuesta TwiML
    response = VoiceResponse()
    
    # Mensaje de recordatorio
    mensaje = (f"Hola, te llamamos para recordarte que tienes una cita "
              f"el {fecha} en la {horario}. "
              f"Tu número de confirmación es {cita_id}. "
              f"Si necesitas cancelar o reprogramar, puedes llamarnos. "
              f"Gracias y que tengas un buen día.")
    
    response.say(
        mensaje,
        voice='Polly.Mia',
        language='es-MX'
    )
    
    response.hangup()
    
    return Response(content=str(response), media_type="application/xml")


@router.post("/voice/status")
async def call_status(
    CallSid: str = Form(...),
    CallStatus: str = Form(...)
):
    """
    Webhook para recibir actualizaciones de estado de la llamada
    """
    print(f"📊 Estado de llamada {CallSid}: {CallStatus}")
    
    if CallStatus in ['completed', 'failed', 'busy', 'no-answer']:
        # Limpiar sesión si existe
        if CallSid in call_sessions:
            agent = call_sessions[CallSid]
            agent.end_call(transferred=False)
            del call_sessions[CallSid]
    
    return {"status": "ok"}