from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any
import uuid

from src.agents.voice_agent import VoiceAgent
from src.integrations.mock_crm import mock_crm
from src.integrations.llm_client import llm_client


router = APIRouter()

# Almacenamiento en memoria de sesiones activas
active_sessions: Dict[str, VoiceAgent] = {}


class ChatRequest(BaseModel):
    """Modelo para requests de chat"""
    session_id: Optional[str] = None
    message: str


class ChatResponse(BaseModel):
    """Modelo para responses de chat"""
    session_id: str
    response: str
    intent: str
    confidence: float
    should_transfer: bool
    should_end: bool


@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """
    Endpoint principal para conversación por texto (simulación antes de integrar voz)
    
    Args:
        request: ChatRequest con session_id opcional y mensaje
        
    Returns:
        ChatResponse con la respuesta del agente
    """
    try:
        # Obtener o crear sesión
        session_id = request.session_id or str(uuid.uuid4())
        
        if session_id not in active_sessions:
            active_sessions[session_id] = VoiceAgent(call_id=session_id)
        
        agent = active_sessions[session_id]
        
        # Procesar mensaje
        result = agent.process_user_input(request.message)
        
        # Si debe terminar o transferir, limpiar sesión
        if result["should_end"] or result["should_transfer"]:
            agent.end_call(transferred=result["should_transfer"])
            del active_sessions[session_id]
        
        return ChatResponse(
            session_id=session_id,
            response=result["response"],
            intent=result["intent"],
            confidence=result["confidence"],
            should_transfer=result["should_transfer"],
            should_end=result["should_end"]
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/session/{session_id}/summary")
async def get_session_summary(session_id: str):
    """
    Obtiene el resumen de una sesión activa
    
    Args:
        session_id: ID de la sesión
        
    Returns:
        Dict con el resumen de la conversación
    """
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Sesión no encontrada")
    
    agent = active_sessions[session_id]
    summary = agent.get_conversation_summary()
    
    return {
        "session_id": session_id,
        "summary": summary,
        "turn_count": agent.turn_count,
        "context": agent.context
    }


@router.delete("/session/{session_id}")
async def end_session(session_id: str):
    """
    Finaliza una sesión manualmente
    
    Args:
        session_id: ID de la sesión
        
    Returns:
        Dict con confirmación
    """
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Sesión no encontrada")
    
    agent = active_sessions[session_id]
    agent.end_call(transferred=False)
    del active_sessions[session_id]
    
    return {"message": "Sesión finalizada", "session_id": session_id}


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "active_sessions": len(active_sessions)
    }


@router.get("/llm-stats")
async def get_llm_statistics():
    """
    Obtiene estadísticas de uso de LLM (Groq vs Gemini)
    Útil para monitorear qué modelo se está usando más
    """
    stats = llm_client.get_stats()
    return {
        "message": "Estadísticas de uso de LLM",
        "statistics": stats,
        "info": {
            "primary_provider": "Groq (Llama 3.3 70B)",
            "fallback_provider": "Gemini 2.0 Flash",
            "strategy": "Groq para casos simples, Gemini para casos complejos"
        }
    }


@router.post("/llm-stats/reset")
async def reset_llm_statistics():
    """Resetea las estadísticas de uso de LLM"""
    llm_client.reset_stats()
    return {"message": "Estadísticas reseteadas"}


# Endpoints de testing para el Mock CRM

@router.get("/test/orders/{order_id}")
async def test_get_order(order_id: str):
    """Endpoint de prueba para consultar pedidos"""
    return mock_crm.get_order_status(order_id)


@router.post("/test/orders")
async def test_add_order(order_id: str, status: str, producto: str):
    """Endpoint de prueba para agregar pedidos"""
    mock_crm.add_test_order(order_id, status, producto)
    return {"message": "Pedido agregado", "order_id": order_id}


@router.get("/test/appointments")
async def test_list_appointments():
    """Endpoint de prueba para listar citas"""
    return mock_crm.list_all_appointments()