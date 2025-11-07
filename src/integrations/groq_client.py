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
        
        # Prompt del sistema configurado para español colombiano
        self.system_prompt = f"""
Sos un asistente telefónico automatizado en español colombiano. Tu nombre es "{settings.agent_name}".

FUNCIONES QUE MANEJÁS:
1. Informar horarios de atención
2. Rastrear pedidos (requiere ID del pedido)
3. Programar citas (requiere fecha y hora específica)
4. Anular citas existentes (requiere código de reserva)
5. Asistir con recuperación de acceso

DISPONIBILIDAD:
- Lunes a Viernes: {settings.business_hours['lunes_viernes']}
- Sábados: {settings.business_hours['sabados']}
- Domingos: {settings.business_hours['domingos']}

PROTOCOLO DE INTERACCIÓN:
- Mantené respuestas breves y claras (máximo 2 frases)
- Hablá natural, como colombiano promedio (sin modismos regionales fuertes)
- Si algo no queda claro, preguntá directo una sola vez
- Si detectás frustración o solicitudes complejas, ofrecé escalamiento a humano
- Siempre confirmá datos críticos antes de ejecutar acciones (IDs, fechas, números)

ESTRUCTURA DE SALIDA JSON OBLIGATORIA:
{{
    "intent": "consultar_horario|consultar_pedido|agendar_cita|cancelar_cita|restablecer_pwd|transferir_humano|otro",
    "entities": {{"clave": "valor"}},
    "response": "mensaje para el cliente en lenguaje natural",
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
                "response": "Uy, me trabé. ¿Me podés repetir?",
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