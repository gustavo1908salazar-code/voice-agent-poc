"""
Agente de ventas persuasivo para llamadas salientes
Usa técnicas AIDA (Atención, Interés, Deseo, Acción) y manejo de objeciones
"""
from typing import Dict, Any, List, Optional
from src.integrations.llm_client import llm_client
from src.integrations.product_manager import product_manager
from src.integrations.lead_manager import lead_manager
from src.utils.logger import log_call_event
from datetime import datetime


class SalesAgent:
    """
    Agente conversacional optimizado para ventas outbound
    Persuasivo, empático y orientado a resultados
    """
    
    def __init__(self, lead_id: str, product_id: str, call_id: str = None):
        self.lead_id = lead_id
        self.product_id = product_id
        self.call_id = call_id or f"SALE-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        # Obtener información del lead y producto
        self.lead = lead_manager.get_lead(lead_id)
        self.product = product_manager.get_product(product_id)
        
        # Historial de conversación
        self.conversation_history = []
        self.turn_count = 0
        
        # Estado de la venta
        self.sale_stage = "opening"  # opening, presentation, objection_handling, closing, completed
        self.objections_raised = []
        self.interest_level = 0  # 0-10
        
        # Iniciar llamada
        log_call_event(self.call_id, "call_start", {
            "type": "outbound_sales",
            "lead_id": lead_id,
            "product_id": product_id,
            "lead_name": self.lead.get("name") if self.lead else "Unknown"
        })
    
    def get_opening_message(self) -> str:
        """Mensaje inicial de la llamada de ventas - directo al grano con INFO COMPLETA"""
        if not self.lead or not self.product:
            return "Hola, ¿cómo estás? Soy Sofía, te llamo para contarte sobre una excelente oportunidad."
        
        lead_name = self.lead.get("name", "").split()[0]  # Primer nombre
        product_name = self.product.get("name", "nuestro producto")
        price = self.product.get("price", 0)
        currency = "pesos colombianos" if self.product.get("currency") == "COP" else "dólares"
        main_benefit = self.product.get("benefits", ["mejorar tu vida"])[0]
        
        # Verificar si es seguimiento
        has_previous_calls = len(self.lead.get("call_history", [])) > 0
        
        if has_previous_calls:
            # Seguimiento - recordar y dar nueva info
            urgency = self.product.get("promotion", {}).get("urgency", "hay una promoción especial")
            return (
                f"¡Hola {lead_name}! Soy Sofía. "
                f"Te llamo de vuelta sobre {product_name}. "
                f"Mirá, {urgency}. "
                f"Te lo puedo dejar en solo {price:,.0f} {currency}. "
                f"¿Lo separamos ahora?"
            )
        else:
            # Primera llamada - INFO COMPLETA desde el inicio
            discount = self.product.get("promotion", {}).get("discount_percentage", 0)
            
            opening = (
                f"¡Hola {lead_name}! Soy Sofía. "
                f"Te contacto porque tenemos {product_name}, "
                f"que te va a ayudar a {main_benefit}. "
            )
            
            if discount > 0:
                original_price = price / (1 - discount/100)
                opening += (
                    f"Normalmente cuesta {original_price:,.0f} {currency}, "
                    f"pero hoy tenemos un {discount} por ciento de descuento, "
                    f"así que te queda en solo {price:,.0f} {currency}. "
                )
            else:
                opening += f"Tiene un precio de {price:,.0f} {currency}. "
            
            opening += "Dejame contarte más detalles rápido."
            
            return opening
    
    def process_user_input(self, user_input: str) -> Dict[str, Any]:
        """
        Procesa la respuesta del cliente y genera siguiente mensaje
        
        Returns:
            Dict con response, should_end, sale_outcome
        """
        self.turn_count += 1
        
        # Construir contexto para el LLM
        system_context = self._build_sales_context()
        
        # Agregar mensaje del usuario al historial
        self.conversation_history.append({
            "role": "user",
            "content": user_input
        })
        
        # Procesar con LLM
        result = llm_client.process_message(
            user_input,
            conversation_history=self.conversation_history,
            mode="sales"  # Modo especial de ventas
        )
        
        # Analizar respuesta
        self._analyze_user_response(user_input, result)
        
        # Agregar respuesta al historial
        self.conversation_history.append({
            "role": "assistant",
            "content": result["response"]
        })
        
        # Determinar si terminar la llamada
        should_end = self._should_end_call(result)
        sale_outcome = self._determine_outcome(result)
        
        # Log del turno
        log_call_event(self.call_id, "turn", {
            "turn": self.turn_count,
            "user_input": user_input,
            "stage": self.sale_stage,
            "interest_level": self.interest_level,
            "response": result["response"]
        })
        
        return {
            "response": result["response"],
            "should_end": should_end,
            "sale_outcome": sale_outcome,
            "interest_level": self.interest_level,
            "stage": self.sale_stage
        }
    
    def _build_sales_context(self) -> str:
        """Construye contexto completo para el LLM con info del producto y lead"""
        if not self.product:
            return ""
        
        context = f"""
CONTEXTO DE VENTA:

LEAD:
- Nombre: {self.lead.get('name')}
- Interés inicial: {self.product['name']}
- Notas: {self.lead.get('notes', 'Sin notas')}

PRODUCTO A VENDER:
- Nombre: {self.product['name']}
- Descripción: {self.product['description']}
- Precio: ${self.product['price']:,} {self.product['currency']}
- Beneficios: {', '.join(self.product['benefits'][:4])}

PROMOCIÓN ACTIVA:
{self.product['promotion'].get('urgency', 'Sin promoción activa')}

ETAPA ACTUAL: {self.sale_stage}
NIVEL DE INTERÉS: {self.interest_level}/10
OBJECIONES IDENTIFICADAS: {', '.join(self.objections_raised) if self.objections_raised else 'Ninguna'}

RESPUESTAS A OBJECIONES PREPARADAS:
"""
        
        for obj_type, response in self.product.get('objections_responses', {}).items():
            context += f"- Si dice '{obj_type}': {response}\n"
        
        return context
    
    def _analyze_user_response(self, user_input: str, llm_result: Dict[str, Any]):
        """Analiza la respuesta del usuario para ajustar estrategia"""
        user_lower = user_input.lower()
        
        # Detectar interés
        positive_signals = ['sí', 'si', 'interesa', 'me gusta', 'cuánto', 'precio', 'cómo', 'más información']
        negative_signals = ['no', 'gracias', 'ocupado', 'no me interesa', 'colgar', 'adiós']
        
        for signal in positive_signals:
            if signal in user_lower:
                self.interest_level = min(10, self.interest_level + 2)
                break
        
        for signal in negative_signals:
            if signal in user_lower:
                self.interest_level = max(0, self.interest_level - 1)
                break
        
        # Detectar objeciones
        if 'caro' in user_lower or 'precio' in user_lower:
            if 'precio' not in self.objections_raised:
                self.objections_raised.append('precio')
        
        if 'tiempo' in user_lower or 'ocupado' in user_lower:
            if 'tiempo' not in self.objections_raised:
                self.objections_raised.append('tiempo')
        
        if 'duda' in user_lower or 'no sé' in user_lower or 'pensarlo' in user_lower:
            if 'duda' not in self.objections_raised:
                self.objections_raised.append('duda')
        
        # Actualizar etapa
        if self.turn_count <= 2:
            self.sale_stage = "opening"
        elif self.turn_count <= 4:
            self.sale_stage = "presentation"
        elif len(self.objections_raised) > 0:
            self.sale_stage = "objection_handling"
        elif self.interest_level >= 7:
            self.sale_stage = "closing"
    
    def _should_end_call(self, llm_result: Dict[str, Any]) -> bool:
        """Determina si debe terminar la llamada"""
        # Terminar si:
        # 1. Cliente expresamente quiere colgar
        # 2. Se completó la venta
        # 3. Cliente rechazó definitivamente
        # 4. Más de 8 turnos sin progreso
        
        intent = llm_result.get("intent", "")
        
        if intent in ["colgar", "despedida", "transferir_humano"]:
            return True
        
        if self.sale_stage == "completed":
            return True
        
        if self.turn_count > 8 and self.interest_level < 4:
            return True  # Llamada improductiva
        
        return False
    
    def _determine_outcome(self, llm_result: Dict[str, Any]) -> str:
        """Determina el resultado de la venta"""
        if self.interest_level >= 8:
            return "vendido"
        elif self.interest_level >= 5:
            return "interesado"
        elif self.interest_level >= 3:
            return "contactado"
        else:
            return "no_interesado"
    
    def end_call(self, outcome: str = None):
        """Finaliza la llamada y guarda estadísticas"""
        if outcome is None:
            outcome = self._determine_outcome({})
        
        # Registrar llamada en el lead
        lead_manager.add_call_record(
            lead_id=self.lead_id,
            duration=self.turn_count * 30,  # Estimación: 30 seg por turno
            outcome=outcome,
            notes=f"Etapa final: {self.sale_stage}, Interés: {self.interest_level}/10"
        )
        
        # Log final
        log_call_event(self.call_id, "call_end", {
            "total_turns": self.turn_count,
            "outcome": outcome,
            "interest_level": self.interest_level,
            "final_stage": self.sale_stage,
            "objections_handled": self.objections_raised
        })
        
        print(f"📞 Llamada finalizada - Lead: {self.lead_id} - Outcome: {outcome}")


# Función helper para crear agente de ventas
def create_sales_agent(lead_id: str, product_id: str) -> SalesAgent:
    """Crea una instancia del agente de ventas"""
    return SalesAgent(lead_id=lead_id, product_id=product_id)
