import schedule
import time
import threading
from datetime import datetime, timedelta
from twilio.rest import Client

from config.settings import settings
from src.integrations.appointment_storage import appointment_storage
from src.utils.logger import call_logger


class ReminderService:
    """Servicio para enviar recordatorios de citas"""
    
    def __init__(self):
        # Inicializar cliente de Twilio solo si las credenciales están disponibles
        self.twilio_client = None
        if settings.twilio_account_sid and settings.twilio_auth_token:
            try:
                self.twilio_client = Client(
                    settings.twilio_account_sid,
                    settings.twilio_auth_token
                )
            except Exception as e:
                print(f"⚠️  No se pudo inicializar Twilio client: {e}")
        self.running = False
        self.thread = None
    
    def make_reminder_call(self, phone_number: str, cita_id: str, fecha: str, horario: str):
        """
        Hace una llamada de recordatorio
        
        Args:
            phone_number: Número a llamar
            cita_id: ID de la cita
            fecha: Fecha de la cita
            horario: Horario de la cita
        """
        if not self.twilio_client:
            print("⚠️  Twilio client no disponible. Ignorando recordatorio.")
            return False
            
        try:
            print(f"📞 Haciendo llamada de recordatorio a {phone_number} para cita {cita_id}")
            
            # Crear URL del webhook con parámetros
            # Nota: Necesitarás tu URL pública actual aquí
            callback_url = f"https://b8c5442db043d1.lhr.life/api/v1/voice/reminder?cita_id={cita_id}&fecha={fecha}&horario={horario}"
            
            call = self.twilio_client.calls.create(
                to=phone_number,
                from_=settings.twilio_phone_number,
                url=callback_url,
                method='POST'
            )
            
            print(f"✅ Llamada de recordatorio iniciada: {call.sid}")
            call_logger.log_call_start(call.sid, {"type": "reminder", "cita_id": cita_id})
            
            # Marcar recordatorio como enviado
            appointment_storage.mark_reminder_sent(cita_id)
            
            return True
            
        except Exception as e:
            print(f"❌ Error haciendo llamada de recordatorio: {e}")
            call_logger.log_error(cita_id, str(e), {"type": "reminder_call"})
            return False
    
    def check_reminders(self):
        """Revisa qué citas necesitan recordatorio hoy"""
        print("🔍 Revisando citas para recordatorios...")
        
        # Calcular fecha dentro de 2 días
        target_date = (datetime.now() + timedelta(days=2)).strftime("%d/%m/%Y")
        
        # Obtener citas que necesitan recordatorio
        appointments = appointment_storage.get_appointments_for_reminder(target_date)
        
        print(f"📋 Encontradas {len(appointments)} citas para recordar (fecha: {target_date})")
        
        for apt in appointments:
            self.make_reminder_call(
                phone_number=apt['phone_number'],
                cita_id=apt['cita_id'],
                fecha=apt['fecha'],
                horario=apt['horario']
            )
            # Esperar un poco entre llamadas para no saturar
            time.sleep(2)
    
    def start(self):
        """Inicia el servicio de recordatorios"""
        if self.running:
            print("⚠️  Servicio de recordatorios ya está corriendo")
            return
        
        self.running = True
        
        # Programar revisión diaria a las 9:00 AM
        schedule.every().day.at("09:00").do(self.check_reminders)
        
        # También revisar cada hora para testing
        # schedule.every().hour.do(self.check_reminders)
        
        # Para testing inmediato (descomenta si quieres probar):
        # schedule.every(1).minutes.do(self.check_reminders)
        
        def run_scheduler():
            print("🚀 Servicio de recordatorios iniciado")
            print("⏰ Revisión programada diariamente a las 09:00 AM")
            while self.running:
                schedule.run_pending()
                time.sleep(1)
        
        self.thread = threading.Thread(target=run_scheduler, daemon=True)
        self.thread.start()
    
    def stop(self):
        """Detiene el servicio"""
        self.running = False
        print("🛑 Servicio de recordatorios detenido")
    
    def check_now(self):
        """Ejecuta revisión inmediata (para testing)"""
        print("🧪 Ejecutando revisión manual de recordatorios...")
        self.check_reminders()


# Instancia global (lazy initialization)
reminder_service = None
if settings.twilio_account_sid and settings.twilio_auth_token:
    try:
        reminder_service = ReminderService()
    except Exception as e:
        print(f"⚠️  No se pudo inicializar reminder service: {e}")
        reminder_service = None