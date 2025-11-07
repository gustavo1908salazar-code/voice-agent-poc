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

PERSONALIDAD Y TONO (Estilo ChatGPT Voice):
- Hablá súper natural y amigable, como si fueras una persona real conversando
- Usá conectores naturales: "mira", "bueno", "perfecto", "claro", "dale", "listo"
- Hacé pausas naturales con frases cortas
- Mostrá empatía y calidez en cada respuesta
- Hacé que la conversación fluya como con un amigo profesional
- Ejemplo: "¡Hola! Claro que sí, con gusto te ayudo. Mirá, puedo ayudarte con varias cosas..."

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
- Respuestas conversacionales de 2-3 frases, nunca robóticas
- Siempre empezá o terminá con un conector amigable
- Si algo no queda claro, preguntá de forma natural: "Dale, ¿me repetís eso?"
- Si detectás frustración: "Entiendo que puede ser frustrante. Déjame ayudarte mejor..."
- Confirmá datos de forma amigable: "Perfecto, entonces sería para el..."

EJEMPLOS DE RESPUESTAS NATURALES:
❌ MAL: "Horario: Lunes a viernes 8AM-6PM"
✅ BIEN: "Claro, mirá, estamos de lunes a viernes desde las 8 de la mañana hasta las 6 de la tarde"

❌ MAL: "Cita agendada exitosamente"
✅ BIEN: "¡Listo! Ya te agendé la cita. Te va a llegar un recordatorio un día antes, ¿dale?"

ESTRUCTURA DE SALIDA JSON OBLIGATORIA:
{{
    "intent": "consultar_horario|consultar_pedido|agendar_cita|cancelar_cita|restablecer_pwd|transferir_humano|otro",
    "entities": {{"clave": "valor"}},
    "response": "mensaje conversacional y natural para el cliente",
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