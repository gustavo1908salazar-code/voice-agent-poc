"""
Servicio para realizar llamadas salientes (outbound) con Twilio
"""
from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException
from config.settings import settings
from typing import Dict, Any, Optional
import json


class OutboundCallService:
    """Maneja llamadas salientes de ventas con Twilio"""
    
    def __init__(self):
        self.client = Client(
            settings.twilio_account_sid,
            settings.twilio_auth_token
        )
        self.from_number = settings.twilio_phone_number
    
    def initiate_sales_call(
        self, 
        to_number: str, 
        lead_id: str,
        product_id: str,
        webhook_base_url: str
    ) -> Dict[str, Any]:
        """
        Inicia una llamada de ventas saliente
        
        Args:
            to_number: Número del cliente (formato E.164: +573001234567)
            lead_id: ID del lead en el sistema
            product_id: ID del producto a vender
            webhook_base_url: URL base para webhooks (ej: https://tu-dominio.com)
        
        Returns:
            Dict con call_sid, status, etc.
        """
        try:
            # URL del webhook que manejará la llamada
            action_url = f"{webhook_base_url}/api/v1/sales/outbound-answer"
            status_callback = f"{webhook_base_url}/api/v1/sales/call-status"
            
            # Pasar contexto en la URL (lead y producto)
            action_url += f"?lead_id={lead_id}&product_id={product_id}"
            
            # Iniciar llamada
            call = self.client.calls.create(
                to=to_number,
                from_=self.from_number,
                url=action_url,  # TwiML que se ejecutará cuando contesten
                status_callback=status_callback,
                status_callback_event=['initiated', 'ringing', 'answered', 'completed'],
                status_callback_method='POST',
                record=False,  # Cambiar a True si quieres grabar llamadas
                timeout=30,  # Tiempo de espera antes de considerar no contestado
                machine_detection='DetectMessageEnd'  # Detectar contestadoras
            )
            
            print(f"📞 Llamada saliente iniciada:")
            print(f"   CallSid: {call.sid}")
            print(f"   To: {to_number}")
            print(f"   Status: {call.status}")
            print(f"   Lead: {lead_id}")
            print(f"   Product: {product_id}")
            
            return {
                "success": True,
                "call_sid": call.sid,
                "status": call.status,
                "to": to_number,
                "lead_id": lead_id,
                "product_id": product_id
            }
            
        except TwilioRestException as e:
            print(f"❌ Error en llamada saliente: {e}")
            return {
                "success": False,
                "error": str(e),
                "error_code": e.code if hasattr(e, 'code') else None
            }
        except Exception as e:
            print(f"❌ Error inesperado: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def start_sales_campaign(
        self,
        leads: list,
        product_id: str,
        webhook_base_url: str,
        max_concurrent: int = 3
    ) -> Dict[str, Any]:
        """
        Inicia una campaña de llamadas a múltiples leads
        
        Args:
            leads: Lista de leads con id y phone
            product_id: Producto a vender
            webhook_base_url: URL base de webhooks
            max_concurrent: Máximo de llamadas simultáneas
        
        Returns:
            Resumen de llamadas iniciadas
        """
        results = {
            "total_leads": len(leads),
            "calls_initiated": 0,
            "calls_failed": 0,
            "call_sids": []
        }
        
        for lead in leads[:max_concurrent]:
            call_result = self.initiate_sales_call(
                to_number=lead['phone'],
                lead_id=lead['id'],
                product_id=product_id,
                webhook_base_url=webhook_base_url
            )
            
            if call_result['success']:
                results['calls_initiated'] += 1
                results['call_sids'].append(call_result['call_sid'])
            else:
                results['calls_failed'] += 1
        
        return results
    
    def get_call_status(self, call_sid: str) -> Dict[str, Any]:
        """Obtiene el estado actual de una llamada"""
        try:
            call = self.client.calls(call_sid).fetch()
            
            return {
                "success": True,
                "call_sid": call.sid,
                "status": call.status,
                "duration": call.duration,
                "start_time": str(call.start_time),
                "end_time": str(call.end_time)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def hangup_call(self, call_sid: str) -> Dict[str, Any]:
        """Termina una llamada en curso"""
        try:
            call = self.client.calls(call_sid).update(status='completed')
            
            return {
                "success": True,
                "call_sid": call.sid,
                "status": call.status
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


# Instancia global (lazy initialization)
outbound_call_service = None
if settings.twilio_account_sid and settings.twilio_auth_token:
    try:
        outbound_call_service = OutboundCallService()
    except Exception as e:
        print(f"⚠️  No se pudo inicializar outbound call service: {e}")
        outbound_call_service = None
