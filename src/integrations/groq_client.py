from groq import Groq
from typing import Dict, Any
import json
from config.settings import settings


class GroqClient:
    """Cliente para interactuar con la API de Groq"""
    
    def __init__(self):
        # Configurar Groq con la API key
        self.client = Groq(api_key=settings.groq_api_key)
        
        # Modelo a usar (llama3-70b es muy bueno para español)
        self.model = "llama-3.3-70b-versatile"
        
        # System prompt base
        self.system_prompt = f"""
Eres un asistente virtual de servicio al cliente en español colombiano para una empresa.
Tu nombre es "{settings.agent_name}".

TUS CAPACIDADES:
1. Consultar horarios de atención
2. Consultar estado de pedidos (necesitas el id_pedido)
3. Agendar citas (necesitas fecha y horario)
4. Cancelar citas (necesitas el id de la cita)
5. Ayudar a restablecer contraseña

HORARIOS DE ATENCIÓN:
- Lunes a Viernes: {settings.business_hours['lunes_viernes']}
- Sábados: {settings.business_hours['sabados']}
- Domingos: {settings.business_hours['domingos']}

REGLAS IMPORTANTES:
- Sé conciso, amable y natural
- Usa lenguaje colombiano neutro (evita regionalismos muy marcados)
- Si no entiendes algo, pregunta UNA SOLA VEZ más de forma clara
- Si el usuario está frustrado o necesita algo complejo, ofrece transferir a un humano
- SIEMPRE pide confirmación de datos importantes (IDs de pedido, fechas)

FORMATO DE RESPUESTA:
Debes responder SIEMPRE en formato JSON válido con esta estructura:
{{
    "intent": "consultar_horario|consultar_pedido|agendar_cita|cancelar_cita|restablecer_pwd|transferir_humano|otro",
    "entities": {{"clave": "valor"}},
    "response": "texto natural para decir al usuario",
    "action": "query_api|transfer_human|ask_confirmation|continue|complete",
    "confidence": 0.0-1.0,
    "needs_more_info": true/false
}}
"""
    
    def process_message(self, user_message: str, conversation_history: list = None) -> Dict[str, Any]:
        """
        Procesa un mensaje del usuario y devuelve la respuesta estructurada
        
        Args:
            user_message: Texto del usuario
            conversation_history: Lista de mensajes previos [{"role": "user|assistant", "content": "..."}]
        
        Returns:
            Dict con intent, entities, response, action, confidence
        """
        try:
            # Construir mensajes
            messages = [{"role": "system", "content": self.system_prompt}]
            
            # Agregar historial si existe
            if conversation_history:
                for msg in conversation_history[-6:]:  # Solo últimos 6 mensajes
                    messages.append(msg)
            
            # Agregar mensaje actual
            messages.append({"role": "user", "content": user_message})
            
            # Generar respuesta
            chat_completion = self.client.chat.completions.create(
                messages=messages,
                model=self.model,
                temperature=settings.agent_temperature,
                max_tokens=1024,
                response_format={"type": "json_object"}
            )
            
            # Parsear respuesta JSON
            result = self._parse_response(chat_completion.choices[0].message.content)
            
            return result
            
        except Exception as e:
            # Imprimir el error completo en consola
            import traceback
            print("=" * 50)
            print("ERROR EN GROQ CLIENT:")
            print(traceback.format_exc())
            print("=" * 50)
            
            return {
                "intent": "error",
                "entities": {},
                "response": "Disculpa, tuve un problema técnico. ¿Podrías repetir?",
                "action": "continue",
                "confidence": 0.0,
                "needs_more_info": False,
                "error": str(e)
            }
    
    def _parse_response(self, response_text: str) -> Dict[str, Any]:
        """Parsea la respuesta de Groq a JSON"""
        try:
            result = json.loads(response_text)
            
            # Validar campos requeridos
            required_fields = ["intent", "response", "action", "confidence"]
            for field in required_fields:
                if field not in result:
                    result[field] = "unknown" if field != "confidence" else 0.5
            
            # Asegurar que entities existe
            if "entities" not in result:
                result["entities"] = {}
            
            if "needs_more_info" not in result:
                result["needs_more_info"] = False
            
            return result
            
        except json.JSONDecodeError as e:
            # Si falla el parseo, retornar respuesta de emergencia
            return {
                "intent": "otro",
                "entities": {},
                "response": response_text[:200],
                "action": "continue",
                "confidence": 0.3,
                "needs_more_info": False,
                "parse_error": str(e)
            }


# Instancia global del cliente
groq_client = GroqClient()