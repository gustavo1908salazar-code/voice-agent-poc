"""
Rutas API para llamadas salientes de ventas
"""
from fastapi import APIRouter, Form, Response, Request, Query, HTTPException
from twilio.twiml.voice_response import VoiceResponse, Gather
from typing import Optional
import uuid

from src.agents.sales_agent import create_sales_agent
from src.services.outbound_call_service import outbound_call_service
from src.integrations.lead_manager import lead_manager
from src.integrations.product_manager import product_manager
from src.integrations.openai_speech_service import openai_speech_service
from config.settings import settings


router = APIRouter()

# Almacenamiento de sesiones de llamadas salientes
sales_call_sessions = {}
audio_cache = {}  # Cache de audio generado


@router.post("/sales/start-call")
async def start_sales_call(
    request: Request,
    lead_id: str,
    product_id: str,
    webhook_url: Optional[str] = None  # URL pública del túnel
):
    """
    Inicia una llamada de ventas a un lead específico
    
    Query params:
        lead_id: ID del lead a llamar
        product_id: ID del producto a vender
        webhook_url: URL pública del túnel (ej: https://abc123.lhr.life)
    """
    # Verificar que el lead y producto existen
    lead = lead_manager.get_lead(lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead no encontrado")
    
    product = product_manager.get_product(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    
    # Usar webhook_url si se proporciona, sino usar request.base_url
    if webhook_url:
        webhook_base_url = webhook_url.rstrip('/')
    else:
        webhook_base_url = str(request.base_url).rstrip('/')
    
    # Iniciar llamada
    result = outbound_call_service.initiate_sales_call(
        to_number=lead['phone'],
        lead_id=lead_id,
        product_id=product_id,
        webhook_base_url=webhook_base_url
    )
    
    return result


@router.post("/sales/start-campaign")
async def start_sales_campaign(
    request: Request,
    product_id: str,
    lead_status: str = "nuevo",
    max_calls: int = 5
):
    """
    Inicia una campaña de llamadas a múltiples leads
    
    Query params:
        product_id: Producto a vender
        lead_status: Estado de leads a llamar (default: nuevo)
        max_calls: Máximo de llamadas a iniciar (default: 5)
    """
    # Obtener leads
    leads = lead_manager.get_leads_by_status(lead_status)
    
    if not leads:
        return {
            "success": False,
            "error": f"No hay leads con status '{lead_status}'"
        }
    
    # Limitar número de leads
    leads = leads[:max_calls]
    
    # Obtener URL base
    webhook_base_url = str(request.base_url).rstrip('/')
    
    # Iniciar campaña
    result = outbound_call_service.start_sales_campaign(
        leads=leads,
        product_id=product_id,
        webhook_base_url=webhook_base_url,
        max_concurrent=max_calls
    )
    
    return result


@router.post("/sales/outbound-answer")
async def handle_outbound_answer(
    request: Request,
    lead_id: str = Query(...),
    product_id: str = Query(...),
    CallSid: str = Form(...),
    CallStatus: str = Form(None),
    AnsweredBy: str = Form(None)  # human, machine_start, machine_end_beep, etc.
):
    """
    Webhook que se ejecuta cuando el cliente contesta la llamada saliente
    """
    print(f"📞 Llamada saliente contestada:")
    print(f"   CallSid: {CallSid}")
    print(f"   Lead: {lead_id}")
    print(f"   Product: {product_id}")
    print(f"   AnsweredBy: {AnsweredBy}")
    
    # Si es contestadora, colgar
    if AnsweredBy and AnsweredBy.startswith('machine'):
        print(f"📠 Contestadora detectada, terminando llamada")
        lead_manager.add_call_record(
            lead_id=lead_id,
            duration=0,
            outcome="contestadora",
            notes="Contestadora automática detectada"
        )
        
        response = VoiceResponse()
        response.hangup()
        return Response(content=str(response), media_type="application/xml")
    
    # Crear agente de ventas para esta llamada
    sales_agent = create_sales_agent(lead_id=lead_id, product_id=product_id)
    sales_call_sessions[CallSid] = sales_agent
    
    # Generar mensaje de apertura
    opening_message = sales_agent.get_opening_message()
    
    # Generar audio
    audio_id = str(uuid.uuid4())
    audio_cache[audio_id] = {
        "text": opening_message,
        "intent": "bienvenida",
        "confidence": 1.0
    }
    
    # TwiML response
    response = VoiceResponse()
    base_url = str(request.base_url).rstrip('/')
    audio_url = f"{base_url}/api/v1/sales/audio/{audio_id}"
    response.play(audio_url)
    
    # Esperar respuesta del cliente
    gather = Gather(
        input='speech',
        action='/api/v1/sales/process-response',
        method='POST',
        language='es-CO',
        speech_timeout='auto',
        timeout=5,
        hints='sí, no, interesa, precio, cuánto, más información, pensarlo'
    )
    
    response.append(gather)
    
    return Response(content=str(response), media_type="application/xml")


@router.post("/sales/process-response")
async def process_sales_response(
    request: Request,
    CallSid: str = Form(...),
    SpeechResult: Optional[str] = Form(None)
):
    """
    Procesa la respuesta del cliente durante la llamada de ventas
    """
    print(f"🎤 Respuesta del cliente en llamada {CallSid}: {SpeechResult}")
    
    user_input = SpeechResult or "No entendí"
    
    # Obtener agente de ventas de esta llamada
    if CallSid not in sales_call_sessions:
        print(f"⚠️ Sesión no encontrada para {CallSid}")
        # Crear respuesta de error
        response = VoiceResponse()
        response.say("Lo siento, hubo un problema. Te llamaremos luego.", language='es-MX')
        response.hangup()
        return Response(content=str(response), media_type="application/xml")
    
    sales_agent = sales_call_sessions[CallSid]
    
    # Procesar respuesta
    result = sales_agent.process_user_input(user_input)
    
    print(f"🤖 Agente responde: {result['response']}")
    print(f"📊 Stage: {result['stage']} | Interest: {result['interest_level']}/10")
    
    # Generar audio
    audio_id = str(uuid.uuid4())
    audio_cache[audio_id] = {
        "text": result['response'],
        "intent": result['stage'],
        "confidence": 1.0
    }
    
    response = VoiceResponse()
    base_url = str(request.base_url).rstrip('/')
    audio_url = f"{base_url}/api/v1/sales/audio/{audio_id}"
    response.play(audio_url)
    
    # Decidir si continuar o terminar
    if result['should_end']:
        # Mensaje de cierre
        if result['sale_outcome'] == 'vendido':
            goodbye_msg = "¡Perfecto! Te vamos a enviar toda la información. Gracias por tu compra. ¡Hasta pronto!"
        elif result['sale_outcome'] == 'interesado':
            goodbye_msg = "Dale, entiendo. Te voy a enviar más información y te llamo en unos días. ¡Que tengas un excelente día!"
        else:
            goodbye_msg = "Entiendo, no hay problema. Gracias por tu tiempo. ¡Que estés muy bien!"
        
        goodbye_audio_id = str(uuid.uuid4())
        audio_cache[goodbye_audio_id] = {
            "text": goodbye_msg,
            "intent": "despedida",
            "confidence": 1.0
        }
        response.play(f"{base_url}/api/v1/sales/audio/{goodbye_audio_id}")
        response.hangup()
        
        # Finalizar agente
        sales_agent.end_call(result['sale_outcome'])
        del sales_call_sessions[CallSid]
    else:
        # Continuar conversación
        gather = Gather(
            input='speech',
            action='/api/v1/sales/process-response',
            method='POST',
            language='es-CO',
            speech_timeout='auto',
            timeout=5,
            hints='sí, no, interesa, precio, cuánto, más información, pensarlo, caro, tiempo'
        )
        response.append(gather)
    
    return Response(content=str(response), media_type="application/xml")


@router.get("/sales/audio/{audio_id}")
async def serve_sales_audio(audio_id: str):
    """Sirve audio generado para llamadas de ventas"""
    if audio_id not in audio_cache:
        return Response(content="Audio not found", status_code=404)
    
    audio_data = audio_cache[audio_id]
    text = audio_data["text"]
    intent = audio_data.get("intent", "neutral")
    confidence = audio_data.get("confidence", 1.0)
    
    try:
        # Generar audio con OpenAI TTS
        audio_bytes = openai_speech_service.text_to_speech_with_context(
            text, intent, confidence
        )
        del audio_cache[audio_id]
        
        return Response(
            content=audio_bytes,
            media_type="audio/mpeg",
            headers={
                "Content-Disposition": "inline",
                "Cache-Control": "no-cache"
            }
        )
    except Exception as e:
        print(f"❌ Error generando audio: {e}")
        return Response(content="Error generating audio", status_code=500)


@router.post("/sales/call-status")
async def sales_call_status(
    CallSid: str = Form(...),
    CallStatus: str = Form(...),
    CallDuration: Optional[str] = Form(None)
):
    """
    Webhook para actualizaciones de estado de llamadas salientes
    """
    print(f"📊 Estado de llamada {CallSid}: {CallStatus}")
    
    if CallStatus == 'completed':
        # Limpiar sesión si existe
        if CallSid in sales_call_sessions:
            sales_agent = sales_call_sessions[CallSid]
            sales_agent.end_call()
            del sales_call_sessions[CallSid]
    
    return {"status": "ok"}


@router.get("/sales/stats")
async def get_sales_stats():
    """Obtiene estadísticas de ventas"""
    lead_stats = lead_manager.get_stats()
    
    return {
        "leads": lead_stats,
        "active_calls": len(sales_call_sessions),
        "products": len(product_manager.get_all_products())
    }


@router.get("/sales/leads")
async def list_leads(status: Optional[str] = None):
    """Lista leads filtrados por estado"""
    if status:
        leads = lead_manager.get_leads_by_status(status)
    else:
        data = lead_manager._load_leads()
        leads = data.get("leads", [])
    
    return {
        "total": len(leads),
        "leads": leads
    }


@router.post("/sales/leads")
async def create_lead(
    name: str,
    phone: str,
    interest_product: str,
    source: str = "manual",
    notes: str = ""
):
    """Crea un nuevo lead"""
    result = lead_manager.create_lead(
        name=name,
        phone=phone,
        interest_product=interest_product,
        source=source,
        notes=notes
    )
    return result


@router.get("/sales/products")
async def list_products():
    """Lista todos los productos"""
    products = product_manager.get_all_products()
    return {
        "total": len(products),
        "products": products
    }
