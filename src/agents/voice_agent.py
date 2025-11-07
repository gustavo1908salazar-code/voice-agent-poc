from typing import Dict, Any, List, Optional
import time
from datetime import datetime

from src.integrations.llm_client import llm_client
from config.settings import settings
from src.integrations.mock_crm import mock_crm
from src.utils.logger import call_logger


class VoiceAgent:
    """Agente conversacional con LLM híbrido"""
    
    def __init__(self, call_id: str, phone_number: str = None):
        self.call_id = call_id
        self.phone_number = phone_number
        self.conversation_history: List[Dict[str, str]] = []
        self.turn_count = 0
        self.start_time = datetime.now()
        self.context = {
            "entities": {},
            "pending_confirmations": [],
            "last_intent": None
        }
        
        call_logger.log_call_start(self.call_id)
    
    def process_user_input(self, user_input: str) -> Dict[str, Any]:
        """Procesa input del usuario y genera respuesta"""
        start_time = time.time()
        self.turn_count += 1
        
        try:
            self.conversation_history.append({
                "role": "user",
                "content": user_input
            })
            
            llm_response = llm_client.process_message(
                user_input, 
                self.conversation_history
            )
            
            intent = llm_response.get("intent")
            entities = llm_response.get("entities", {})
            action = llm_response.get("action")
            confidence = llm_response.get("confidence", 0.0)
            llm_used = llm_response.get("llm_used", "unknown")
            
            print(f"🤖 LLM: {llm_used.upper()}")
            
            final_response = llm_response.get("response")
            should_transfer = False
            
            if action == "query_api":
                api_result = self._execute_api_action(intent, entities)
                final_response = api_result.get("message", final_response)
            
            elif action == "transfer_human":
                should_transfer = True
                final_response = "Parce, veo que necesitás algo más específico. Te paso con uno de nuestros asesores que te ayuda mejor. Dame un segundo."
            
            self.conversation_history.append({
                "role": "assistant",
                "content": final_response
            })
            
            # 5. Actualizar contexto
            self.context["entities"].update(entities)
            self.context["last_intent"] = intent
            
            # 6. Calcular latencia y loguear
            latency_ms = (time.time() - start_time) * 1000
            call_logger.log_turn(
                self.call_id,
                self.turn_count,
                user_input,
                intent,
                confidence,
                final_response,
                latency_ms
            )
            
            return {
                "response": final_response,
                "intent": intent,
                "confidence": confidence,
                "action": action,
                "should_transfer": should_transfer,
                "should_end": action == "complete",
                "latency_ms": latency_ms
            }
            
        except Exception as e:
            call_logger.log_error(self.call_id, str(e), {"turn": self.turn_count})
            return {
                "response": "Uy, me quedé pegado un segundo. ¿Me repetís qué necesitabas?",
                "intent": "error",
                "confidence": 0.0,
                "action": "continue",
                "should_transfer": False,
                "should_end": False,
                "error": str(e)
            }
    
    def _execute_api_action(self, intent: str, entities: Dict[str, Any]) -> Dict[str, Any]:
        """Ejecuta llamadas a APIs según el intent"""
        try:
            if intent == "consultar_pedido":
                order_id = entities.get("id_pedido")
                if not order_id:
                    return {
                        "success": False,
                        "message": "Necesito el número de tu pedido para consultarlo."
                    }
                
                result = mock_crm.get_order_status(order_id)
                if result["success"]:
                    message = (f"Tu pedido {order_id} está {result['status']}. "
                             f"Es un {result['producto']}. "
                             f"Fecha estimada de entrega: {result['fecha_estimada']}.")
                else:
                    message = f"No encontré el pedido {order_id}. ¿Podrías verificar el número?"
                
                return {"success": result["success"], "message": message, "data": result}
            
            elif intent == "agendar_cita":
                fecha = entities.get("fecha")
                horario = entities.get("horario")
                
                if not fecha or not horario:
                    return {
                        "success": False,
                        "message": "Necesito la fecha y horario para agendar la cita."
                    }
                
                result = mock_crm.create_appointment(
                    fecha=fecha,
                    horario=horario,
                    canal_contacto=entities.get("canal_contacto")
                )
                
                if result["success"]:
                    message = (f"Listo, agendé tu cita para el {fecha} en la {horario}. "
                             f"Tu número de confirmación es {result['cita_id']}.")
                else:
                    message = "Hubo un problema al agendar la cita. ¿Intentamos de nuevo?"
                
                return {"success": result["success"], "message": message, "data": result}
            
            elif intent == "cancelar_cita":
                cita_id = entities.get("cita_id")
                
                if not cita_id:
                    return {
                        "success": False,
                        "message": "Necesito el número de confirmación de tu cita para cancelarla."
                    }
                
                result = mock_crm.cancel_appointment(cita_id)
                
                if result["success"]:
                    message = f"He cancelado tu cita {cita_id}. ¿Hay algo más en lo que pueda ayudarte?"
                else:
                    message = f"No encontré la cita {cita_id}. ¿Podrías verificar el número?"
                
                return {"success": result["success"], "message": message, "data": result}
            
            elif intent == "restablecer_pwd":
                user_identifier = entities.get("email") or entities.get("telefono")
                
                if not user_identifier:
                    return {
                        "success": False,
                        "message": "Necesito tu correo o número de teléfono para restablecer tu contraseña."
                    }
                
                result = mock_crm.reset_password_flow(user_identifier)
                message = result["mensaje"]
                
                return {"success": result["success"], "message": message, "data": result}
            
            else:
                return {
                    "success": False,
                    "message": "No estoy seguro de cómo ayudarte con eso."
                }
                
        except Exception as e:
            call_logger.log_error(self.call_id, str(e), {"intent": intent, "entities": entities})
            return {
                "success": False,
                "message": "Tuve un problema al procesar tu solicitud. ¿Intentamos de nuevo?"
            }
    
    def end_call(self, transferred: bool = False):
        """Finaliza llamada y guarda métricas"""
        duration_sec = (datetime.now() - self.start_time).total_seconds()
        call_logger.log_call_end(
            self.call_id,
            self.turn_count,
            duration_sec,
            transferred
        )
    
    def get_conversation_summary(self) -> str:
        """Genera resumen para transferencia"""
        summary_parts = [f"Resumen de llamada {self.call_id}:"]
        summary_parts.append(f"Turnos: {self.turn_count}")
        
        if self.context["last_intent"]:
            summary_parts.append(f"Último intent: {self.context['last_intent']}")
        
        if self.context["entities"]:
            summary_parts.append(f"Datos: {self.context['entities']}")
        
        if len(self.conversation_history) >= 2:
            summary_parts.append("\nÚltimos mensajes:")
            for msg in self.conversation_history[-2:]:
                role = "Usuario" if msg["role"] == "user" else "Agente"
                summary_parts.append(f"- {role}: {msg['content'][:100]}")
        
        return "\n".join(summary_parts)