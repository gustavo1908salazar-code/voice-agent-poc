import json
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime
import threading


class AppointmentStorage:
    """Almacenamiento persistente de citas en JSON"""
    
    def __init__(self, file_path: str = "data/appointments.json"):
        self.file_path = Path(file_path)
        self.file_path.parent.mkdir(exist_ok=True)
        self.lock = threading.Lock()
        
        # Crear archivo si no existe
        if not self.file_path.exists():
            self._save_data({"appointments": [], "counter": 1000})
    
    def _load_data(self) -> Dict:
        """Carga datos del archivo JSON"""
        with self.lock:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
    
    def _save_data(self, data: Dict):
        """Guarda datos en el archivo JSON"""
        with self.lock:
            with open(self.file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
    
    def create_appointment(self, fecha: str, horario: str, 
                          phone_number: str, canal_contacto: Optional[str] = None) -> Dict:
        """
        Crea una nueva cita
        
        Args:
            fecha: Fecha de la cita (DD/MM/YYYY)
            horario: Horario (mañana/tarde/hora)
            phone_number: Teléfono del cliente (para recordatorio)
            canal_contacto: Canal preferido
        """
        data = self._load_data()
        
        # Generar ID único
        cita_id = f"CIT{data['counter']}"
        data['counter'] += 1
        
        # Crear cita
        appointment = {
            "cita_id": cita_id,
            "fecha": fecha,
            "horario": horario,
            "phone_number": phone_number,
            "canal_contacto": canal_contacto or "No especificado",
            "status": "Confirmada",
            "reminder_sent": False,
            "created_at": datetime.now().isoformat()
        }
        
        data['appointments'].append(appointment)
        self._save_data(data)
        
        return {
            "success": True,
            "cita_id": cita_id,
            "fecha": fecha,
            "horario": horario,
            "mensaje": f"Cita agendada exitosamente para el {fecha} en la {horario}"
        }
    
    def get_appointments_for_reminder(self, target_date: str) -> List[Dict]:
        """
        Obtiene citas que necesitan recordatorio para una fecha específica
        
        Args:
            target_date: Fecha objetivo en formato DD/MM/YYYY
        
        Returns:
            Lista de citas que necesitan recordatorio
        """
        data = self._load_data()
        appointments_to_remind = []
        
        for apt in data['appointments']:
            if (apt['fecha'] == target_date and 
                apt['status'] == 'Confirmada' and 
                not apt['reminder_sent']):
                appointments_to_remind.append(apt)
        
        return appointments_to_remind
    
    def mark_reminder_sent(self, cita_id: str):
        """Marca una cita como recordatorio enviado"""
        data = self._load_data()
        
        for apt in data['appointments']:
            if apt['cita_id'] == cita_id:
                apt['reminder_sent'] = True
                apt['reminder_sent_at'] = datetime.now().isoformat()
                break
        
        self._save_data(data)
    
    def cancel_appointment(self, cita_id: str) -> Dict:
        """Cancela una cita"""
        data = self._load_data()
        
        for apt in data['appointments']:
            if apt['cita_id'] == cita_id:
                apt['status'] = 'Cancelada'
                apt['cancelled_at'] = datetime.now().isoformat()
                self._save_data(data)
                return {
                    "success": True,
                    "cita_id": cita_id,
                    "mensaje": "Cita cancelada exitosamente"
                }
        
        return {
            "success": False,
            "error": "Cita no encontrada",
            "cita_id": cita_id
        }
    
    def get_all_appointments(self) -> List[Dict]:
        """Obtiene todas las citas"""
        data = self._load_data()
        return data['appointments']


# Instancia global
appointment_storage = AppointmentStorage()