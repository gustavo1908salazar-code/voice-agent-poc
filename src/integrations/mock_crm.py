import random
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from src.integrations.appointment_storage import appointment_storage


class MockCRM:
    """Simulador de APIs de CRM para pruebas"""
    
    # Base de datos simulada en memoria
    orders_db = {
        "12345": {"status": "En preparación", "producto": "Laptop Dell"},
        "67890": {"status": "En camino", "producto": "Mouse inalámbrico"},
        "11111": {"status": "Entregado", "producto": "Teclado mecánico"},
    }
    
    appointments_db = {}
    appointment_counter = 1000
    
    @classmethod
    def get_order_status(cls, order_id: str) -> Dict[str, Any]:
        """
        Simula: GET /orders/{id}
        
        Args:
            order_id: ID del pedido
            
        Returns:
            Dict con status, fecha_estimada, producto
        """
        # Si el pedido existe en nuestra DB
        if order_id in cls.orders_db:
            order = cls.orders_db[order_id]
            fecha_estimada = datetime.now() + timedelta(days=random.randint(1, 5))
            
            return {
                "success": True,
                "order_id": order_id,
                "status": order["status"],
                "producto": order["producto"],
                "fecha_estimada": fecha_estimada.strftime("%d/%m/%Y")
            }
        else:
            # Pedido no encontrado
            return {
                "success": False,
                "error": "Pedido no encontrado",
                "order_id": order_id
            }
    
    @classmethod
    def create_appointment(cls, fecha: str, horario: str, 
                          canal_contacto: Optional[str] = None,
                          phone_number: Optional[str] = None) -> Dict[str, Any]:
        """
        Simula: POST /appointments
        Ahora guarda en JSON para recordatorios
        """
        try:
            # Guardar en almacenamiento persistente
            result = appointment_storage.create_appointment(
                fecha=fecha,
                horario=horario,
                phone_number=phone_number or "No disponible",
                canal_contacto=canal_contacto
            )
            
            return result
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    @classmethod
    @classmethod
    def cancel_appointment(cls, cita_id: str) -> Dict[str, Any]:
        """
        Simula: DELETE /appointments/{id}
        Ahora actualiza el JSON
        """
        return appointment_storage.cancel_appointment(cita_id)
    
    @classmethod
    def get_appointment(cls, cita_id: str) -> Dict[str, Any]:
        """
        Simula: GET /appointments/{id}
        
        Args:
            cita_id: ID de la cita
            
        Returns:
            Dict con detalles de la cita
        """
        if cita_id in cls.appointments_db:
            return {
                "success": True,
                "cita_id": cita_id,
                **cls.appointments_db[cita_id]
            }
        else:
            return {
                "success": False,
                "error": "Cita no encontrada"
            }
    
    @classmethod
    def reset_password_flow(cls, user_identifier: str) -> Dict[str, Any]:
        """
        Simula: POST /auth/reset-password
        Inicia flujo de restablecimiento de contraseña
        
        Args:
            user_identifier: Email o teléfono del usuario
            
        Returns:
            Dict con success y próximos pasos
        """
        # Simular envío de OTP
        otp = str(random.randint(100000, 999999))
        
        return {
            "success": True,
            "user_identifier": user_identifier,
            "otp_sent": True,
            "mensaje": f"Hemos enviado un código de 6 dígitos a {user_identifier}",
            "otp_debug": otp  # Solo para testing, en producción NO retornar
        }
    
    @classmethod
    def add_test_order(cls, order_id: str, status: str, producto: str):
        """Método de utilidad para agregar pedidos de prueba"""
        cls.orders_db[order_id] = {"status": status, "producto": producto}
    
    @classmethod
    def list_all_appointments(cls) -> Dict[str, Any]:
        """Lista todas las citas (útil para debugging)"""
        return {
            "total": len(cls.appointments_db),
            "appointments": cls.appointments_db
        }


# Instancia global
mock_crm = MockCRM()