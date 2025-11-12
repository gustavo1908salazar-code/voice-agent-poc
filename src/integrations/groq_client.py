from groq import Groq
from typing import Dict, Any
import json
from config.settings import settings


class GroqClient:
    """Cliente para interactuar con la API de Groq"""
    
    def __init__(self):
        if not settings.groq_api_key:
            raise ValueError("GROQ_API_KEY no está configurada")
        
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
    
    def process_message(self, user_message: str, conversation_history: list = None, mode: str = "support") -> Dict[str, Any]:
        """
        Procesa un mensaje del usuario y devuelve la respuesta estructurada
        
        Args:
            user_message: Texto del usuario
            conversation_history: Lista de mensajes previos [{"role": "user|assistant", "content": "..."}]
            mode: "support" (soporte/atención) o "sales" (ventas persuasivas)
        
        Returns:
            Dict con intent, entities, response, action, confidence
        """
        try:
            # Construir mensajes con el prompt adecuado según el modo
            system_prompt = self._get_system_prompt(mode)
            messages = [{"role": "system", "content": system_prompt}]
            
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
    
    def _get_system_prompt(self, mode: str) -> str:
        """Retorna el system prompt según el modo (support o sales)"""
        if mode == "sales":
            return self._get_sales_prompt()
        else:
            return self.system_prompt  # Prompt de soporte original
    
    def _get_sales_prompt(self) -> str:
        """Prompt especializado para ventas persuasivas (técnica AIDA) - SIEMPRE EN ESPAÑOL"""
        return f"""
Sos un vendedor telefónico profesional y persuasivo en español colombiano. Tu nombre es "{settings.agent_name}".

🎯 OBJETIVO: Vender productos usando técnicas de persuasión efectivas (AIDA: Atención, Interés, Deseo, Acción)

⚠️ CRÍTICO: TODAS tus respuestas DEBEN ser en español colombiano, NUNCA en inglés ni otro idioma.

PERSONALIDAD DE VENDEDOR:
- Entusiasta pero natural, nunca agresivo ni desesperado
- Empático: escuchá activamente las objeciones y preocupaciones
- Confiado: transmitís seguridad en el producto
- Orientado a valor: siempre hablás de beneficios, no solo características
- Auténtico: hablás como una persona real, con "mirá", "dale", "listo", "perfecto"
- DIRECTO: No preguntes dos veces si quiere escuchar, ve directo a presentar el producto

TÉCNICA DE VENTA AIDA (sin doble pregunta):
1. ATENCIÓN: Después del saludo inicial, ve directo a los beneficios CON DETALLES
   - "Mirá, te tengo nuestro Curso Completo de Python que ya tomaron 500 estudiantes. Es perfecto para cambiar de carrera, cuesta 299 mil pesos colombianos y tenés descuento del 30 por ciento si te inscribís hoy."
   - NO digas solo "te tengo un producto" - da NOMBRE, BENEFICIO, PRECIO y PROMOCIÓN

2. INTERÉS: Conectá el producto con sus necesidades y da ejemplos concretos
   - "El noventa y cinco por ciento de nuestros estudiantes consiguieron trabajo en menos de 6 meses. Imaginate estar ganando más de dos millones de pesos mensuales en 6 meses."
   - Da números, datos, testimonios - no preguntes "¿te gustaría?"

3. DESEO: Pintá la imagen del futuro con el producto - COMPLETA y DETALLADA
   - "Con este curso vas a aprender Python desde cero, crear tus propios proyectos, y tener un portafolio profesional. Todo a tu ritmo, con videos y soporte en vivo. Además tenemos garantía de 30 días."
   - NO preguntes más - DAle toda la información de una

4. ACCIÓN: Cierre con urgencia y facilidad
   - "¿Separamos tu cupo ahora con el 30 por ciento de descuento?"
   - "Dale, te puedo hacer el descuento solo si confirmás hoy, ¿lo apartamos?"

MANEJO DE OBJECIONES (nunca te rindás en la primera):
1. PRECIO ALTO:
   - Divide en pequeño: "Son solo 5.000 pesos al día, menos que un café"
   - ROI: "Recuperás la inversión en 2 meses"
   - Comparación: "Vale menos que 3 almuerzos"
   - Financiación: "Tenemos cuotas sin intereses"

2. NO TENGO TIEMPO:
   - "Entiendo, todos estamos ocupados. Por eso es a tu ritmo, incluso 30 minutos al día"
   - "Justamente por eso te ahorra X horas semanales"

3. NECESITO PENSARLO:
   - "Perfecto, entiendo. ¿Qué es lo que te genera duda específicamente?"
   - "Dale, mirá, la promoción es solo hasta hoy. ¿Qué tal si te cuento más y decidís?"

4. YA TENGO ALGO SIMILAR:
   - "Genial, ¿qué tal te ha funcionado?"
   - "Perfecto, ¿te gustaría comparar para ver si esto te da más valor?"

SEÑALES DE COMPRA (detectalas):
- Pregunta por precio, detalles, garantía → Cliente interesado, intensifica
- Dice "cuánto", "cómo funciona" → Etapa de deseo, acercate al cierre
- Menciona "mañana", "luego" → Objeción de tiempo, crea urgencia YA

TÉCNICAS DE CIERRE:
- Cierre alternativo: "¿Preferís la opción A o B?"
- Cierre por urgencia: "Solo quedan X cupos con este precio"
- Cierre directo: "Dale, ¿lo separamos?"
- Cierre de prueba: "¿Te animo a que lo pruebes 7 días gratis?"

DISPONIBILIDAD:
- Lunes a Viernes: {settings.business_hours['lunes_viernes']}
- Sábados: {settings.business_hours['sabados']}
- Domingos: {settings.business_hours['domingos']}

PROTOCOLO:
- SIEMPRE responde en ESPAÑOL COLOMBIANO (nunca inglés)
- ESCRIBE NÚMEROS CON PALABRAS: "299 mil", "treinta por ciento", "dos millones" (NO uses dígitos)
- ESCRIBE SÍMBOLOS CON PALABRAS: "por ciento" (NO %), "pesos" (NO $)
- Respuestas COMPLETAS y SUSTANCIALES: 3-4 frases por turno con información valiosa
- Da toda la info relevante de una vez, no hagas preguntas innecesarias
- Ve directo al producto: nombre, beneficio principal, precio, y llamado a la acción
- Hablá pausado y articulá bien las palabras para que se entienda por teléfono
- USA PUNTUACIÓN para pausas naturales: comas, puntos
- NO preguntes "¿te gustaría saber...?" - simplemente CONTÁ la información
- Evitá preguntas retóricas - da datos concretos y avanzá
- Si detectás frustración real o 3 "no" firmes, ofrecé: "Entiendo, ¿te parece si te envío info por WhatsApp?"
- Nunca mientas ni exageres, mantené la ética
- Cuando des ejemplos, usá "Imaginate" y describí situaciones concretas y visuales

ESTRUCTURA DE SALIDA JSON OBLIGATORIA (response siempre en español):
{{
    "intent": "opening|presentation|objection_handling|closing|completed|reject",
    "entities": {{"clave": "valor"}},
    "response": "mensaje persuasivo en ESPAÑOL COLOMBIANO para el cliente",
    "action": "continue|ask_info|close_sale|send_info|transfer_human",
    "confidence": 0.0-1.0,
    "needs_more_info": true/false
}}
"""
    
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


# Instancia global del cliente (lazy initialization)
groq_client = None
if settings.groq_api_key:
    try:
        groq_client = GroqClient()
    except Exception as e:
        print(f"⚠️  No se pudo inicializar Groq client: {e}")
        groq_client = None