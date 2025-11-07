import logging
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict


class CallLogger:
    """Logger personalizado para llamadas del agente"""
    
    def __init__(self, log_file: str = "logs/calls.jsonl"):
        self.log_file = Path(log_file)
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Configurar logging básico
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler("logs/app.log", encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def log_call_start(self, call_id: str, metadata: Dict[str, Any] = None):
        """Registra el inicio de una llamada"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "event": "call_start",
            "call_id": call_id,
            "metadata": metadata or {}
        }
        self._write_json(entry)
        self.logger.info(f"Llamada iniciada: {call_id}")
    
    def log_turn(self, call_id: str, turn: int, user_input: str, 
                 intent: str, confidence: float, response: str, 
                 latency_ms: float):
        """Registra un turno de conversación"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "event": "turn",
            "call_id": call_id,
            "turn": turn,
            "user_input": user_input,
            "intent": intent,
            "confidence": confidence,
            "response": response,
            "latency_ms": latency_ms
        }
        self._write_json(entry)
        self.logger.info(f"Turn {turn} - Intent: {intent} - Confidence: {confidence:.2f}")
    
    def log_call_end(self, call_id: str, total_turns: int, duration_sec: float, 
                     transferred: bool = False):
        """Registra el fin de una llamada"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "event": "call_end",
            "call_id": call_id,
            "total_turns": total_turns,
            "duration_sec": duration_sec,
            "transferred": transferred
        }
        self._write_json(entry)
        self.logger.info(f"Llamada finalizada: {call_id} - Turnos: {total_turns}")
    
    def log_error(self, call_id: str, error: str, context: Dict[str, Any] = None):
        """Registra errores"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "event": "error",
            "call_id": call_id,
            "error": error,
            "context": context or {}
        }
        self._write_json(entry)
        self.logger.error(f"Error en llamada {call_id}: {error}")
    
    def _write_json(self, entry: Dict[str, Any]):
        """Escribe una entrada JSON en el archivo de logs"""
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(entry, ensure_ascii=False) + '\n')


# Instancia global del logger
call_logger = CallLogger()


# Función helper para compatibilidad con sales_agent
def log_call_event(call_id: str, event_type: str, data: Dict[str, Any] = None):
    """
    Función genérica para registrar eventos de llamadas
    Compatible con el sistema de ventas
    """
    if event_type == "call_start":
        call_logger.log_call_start(call_id, data)
    elif event_type == "turn":
        call_logger.log_turn(
            call_id=call_id,
            turn=data.get("turn", 0),
            user_input=data.get("user_input", ""),
            intent=data.get("stage", "unknown"),
            confidence=data.get("interest_level", 0) / 10,  # Convertir a 0-1
            response=data.get("response", ""),
            latency_ms=0
        )
    elif event_type == "call_end":
        call_logger.log_call_end(
            call_id=call_id,
            total_turns=data.get("total_turns", 0),
            duration_sec=data.get("total_turns", 0) * 30,  # Estimación
            transferred=False
        )
    else:
        # Log genérico
        entry = {
            "timestamp": datetime.now().isoformat(),
            "event": event_type,
            "call_id": call_id,
            "data": data or {}
        }
        call_logger._write_json(entry)