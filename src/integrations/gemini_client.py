import google.generativeai as genai
from typing import Dict, Any, Optional
import json
from config.settings import settings


class GeminiClient:
    """Cliente para interactuar con la API de Gemini"""
    
    def __init__(self):
        # Configurar Gemini con la API key
        genai.configure(api_key=settings.gemini_api_key)
        
        # Crear modelo con configuración específica
        self.model = genai.GenerativeModel(
            'gemini-2.0-flash',
            generation_config={
                "temperature": settings.agent_temperature,
                "top_p": 0.95,
                "top_k": 40,
                "max_output_tokens": 1024,
            }
        )
        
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
    
    def process_message(self, user_message: str, conversation_history: list = None, mode: str = "support") -> Dict[str, Any]:
        """
        Procesa un mensaje del usuario y devuelve la respuesta estructurada
        
        Args:
            user_message: Texto del usuario
            conversation_history: Lista de mensajes previos [{"role": "user|assistant", "content": "..."}]
            mode: "support" (soporte) o "sales" (ventas)
        
        Returns:
            Dict con intent, entities, response, action, confidence
        """
        try:
            # Construir el prompt completo con el modo adecuado
            full_prompt = self._build_prompt(user_message, conversation_history, mode)
            
            # Generar respuesta
            response = self.model.generate_content(full_prompt)
            
            # Parsear respuesta JSON
            result = self._parse_response(response.text)
            
            return result
            
        except Exception as e:
            # Imprimir el error completo en consola
            import traceback
            print("=" * 50)
            print("ERROR EN GEMINI CLIENT:")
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

    
    def _build_prompt(self, user_message: str, conversation_history: list = None, mode: str = "support") -> str:
        """Construye el prompt completo con historial y modo"""
        system_prompt = self._get_system_prompt(mode)
        prompt_parts = [system_prompt]
        
        # Agregar historial si existe
        if conversation_history:
            prompt_parts.append("\n\nHISTORIAL DE CONVERSACIÓN:")
            for msg in conversation_history[-6:]:  # Solo últimos 6 mensajes
                role = "Usuario" if msg["role"] == "user" else "Asistente"
                prompt_parts.append(f"{role}: {msg['content']}")
        
        # Agregar mensaje actual
        prompt_parts.append(f"\n\nUsuario dice ahora: \"{user_message}\"")
        prompt_parts.append("\nResponde en formato JSON:")
        
        return "\n".join(prompt_parts)
    
    def _get_system_prompt(self, mode: str) -> str:
        """Retorna el system prompt según el modo"""
        if mode == "sales":
            # Usar el mismo prompt de ventas que Groq para consistencia
            return f"""
Sos un vendedor telefónico profesional y persuasivo en español colombiano. Tu nombre es "{settings.agent_name}".

[... mismo prompt de ventas que en Groq ...]
"""
        else:
            return self.system_prompt  # Prompt de soporte original
    
    def _parse_response(self, response_text: str) -> Dict[str, Any]:
        """Parsea la respuesta de Gemini a JSON"""
        try:
            # Limpiar el texto (a veces Gemini agrega ```json o ```)
            clean_text = response_text.strip()
            if clean_text.startswith("```json"):
                clean_text = clean_text[7:]
            if clean_text.startswith("```"):
                clean_text = clean_text[3:]
            if clean_text.endswith("```"):
                clean_text = clean_text[:-3]
            
            clean_text = clean_text.strip()
            
            # Parsear JSON
            result = json.loads(clean_text)
            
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
                "response": response_text[:200],  # Usar parte del texto crudo
                "action": "continue",
                "confidence": 0.3,
                "needs_more_info": False,
                "parse_error": str(e)
            }


# Instancia global del cliente (lazy initialization)
gemini_client = None
if settings.gemini_api_key:
    try:
        gemini_client = GeminiClient()
    except Exception as e:
        print(f"⚠️  No se pudo inicializar Gemini client: {e}")
        gemini_client = None