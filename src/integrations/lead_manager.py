"""
Gestor de leads y prospectos de ventas
"""
import json
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime


class LeadManager:
    """Administra leads/prospectos para llamadas de ventas"""
    
    def __init__(self, filepath: str = "data/leads.json"):
        self.filepath = Path(filepath)
        self.filepath.parent.mkdir(exist_ok=True)
        self._ensure_file_exists()
    
    def _ensure_file_exists(self):
        """Crea el archivo si no existe"""
        if not self.filepath.exists():
            self.filepath.write_text(json.dumps({"leads": []}, indent=2))
    
    def _load_leads(self) -> Dict[str, Any]:
        """Carga leads desde JSON"""
        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {"leads": []}
    
    def _save_leads(self, data: Dict[str, Any]):
        """Guarda leads en JSON"""
        with open(self.filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def get_lead(self, lead_id: str) -> Optional[Dict[str, Any]]:
        """Obtiene un lead por ID"""
        data = self._load_leads()
        for lead in data["leads"]:
            if lead["id"] == lead_id:
                return lead
        return None
    
    def get_lead_by_phone(self, phone: str) -> Optional[Dict[str, Any]]:
        """Obtiene un lead por número de teléfono"""
        data = self._load_leads()
        for lead in data["leads"]:
            if lead["phone"] == phone:
                return lead
        return None
    
    def get_leads_by_status(self, status: str) -> List[Dict[str, Any]]:
        """Obtiene leads por estado: nuevo, contactado, interesado, no_interesado, vendido"""
        data = self._load_leads()
        return [lead for lead in data["leads"] if lead["status"] == status]
    
    def get_leads_by_product(self, product_id: str) -> List[Dict[str, Any]]:
        """Obtiene leads interesados en un producto específico"""
        data = self._load_leads()
        return [lead for lead in data["leads"] if lead.get("interest_product") == product_id]
    
    def create_lead(self, name: str, phone: str, interest_product: str, 
                   source: str = "manual", notes: str = "") -> Dict[str, Any]:
        """Crea un nuevo lead"""
        data = self._load_leads()
        
        # Verificar si ya existe
        existing = self.get_lead_by_phone(phone)
        if existing:
            return {
                "success": False,
                "error": "Lead ya existe con este teléfono",
                "lead_id": existing["id"]
            }
        
        # Generar ID
        lead_id = f"LEAD-{str(len(data['leads']) + 1).zfill(3)}"
        
        new_lead = {
            "id": lead_id,
            "name": name,
            "phone": phone,
            "status": "nuevo",
            "interest_product": interest_product,
            "source": source,
            "call_history": [],
            "notes": notes,
            "created_at": datetime.now().isoformat()
        }
        
        data["leads"].append(new_lead)
        self._save_leads(data)
        
        return {
            "success": True,
            "lead_id": lead_id,
            "lead": new_lead
        }
    
    def update_lead_status(self, lead_id: str, status: str) -> Dict[str, Any]:
        """Actualiza el estado de un lead"""
        data = self._load_leads()
        
        for lead in data["leads"]:
            if lead["id"] == lead_id:
                lead["status"] = status
                lead["updated_at"] = datetime.now().isoformat()
                self._save_leads(data)
                return {
                    "success": True,
                    "lead_id": lead_id,
                    "new_status": status
                }
        
        return {
            "success": False,
            "error": "Lead no encontrado"
        }
    
    def add_call_record(self, lead_id: str, duration: int, outcome: str, 
                       notes: str = "", interested: bool = None) -> Dict[str, Any]:
        """Registra una llamada realizada al lead"""
        data = self._load_leads()
        
        for lead in data["leads"]:
            if lead["id"] == lead_id:
                call_record = {
                    "date": datetime.now().isoformat(),
                    "duration": duration,
                    "outcome": outcome,  # interesado, no_interesado, no_contesta, reagendar, vendido
                    "notes": notes
                }
                
                lead["call_history"].append(call_record)
                
                # Actualizar estado si corresponde
                if outcome == "vendido":
                    lead["status"] = "vendido"
                elif outcome == "interesado":
                    lead["status"] = "interesado"
                elif outcome == "no_interesado":
                    lead["status"] = "no_interesado"
                
                lead["last_contact"] = datetime.now().isoformat()
                self._save_leads(data)
                
                return {
                    "success": True,
                    "lead_id": lead_id,
                    "call_recorded": True
                }
        
        return {
            "success": False,
            "error": "Lead no encontrado"
        }
    
    def get_leads_to_call(self, max_results: int = 10) -> List[Dict[str, Any]]:
        """Obtiene leads pendientes de contactar (nuevos o para seguimiento)"""
        data = self._load_leads()
        
        # Prioridad: nuevos primero, luego interesados sin contacto reciente
        nuevo_leads = [l for l in data["leads"] if l["status"] == "nuevo"]
        interesados = [l for l in data["leads"] if l["status"] == "interesado"]
        
        to_call = nuevo_leads + interesados
        return to_call[:max_results]
    
    def get_stats(self) -> Dict[str, Any]:
        """Obtiene estadísticas de leads"""
        data = self._load_leads()
        total = len(data["leads"])
        
        stats = {
            "total": total,
            "nuevos": len([l for l in data["leads"] if l["status"] == "nuevo"]),
            "contactados": len([l for l in data["leads"] if l["status"] == "contactado"]),
            "interesados": len([l for l in data["leads"] if l["status"] == "interesado"]),
            "no_interesados": len([l for l in data["leads"] if l["status"] == "no_interesado"]),
            "vendidos": len([l for l in data["leads"] if l["status"] == "vendido"]),
            "conversion_rate": 0
        }
        
        if total > 0:
            stats["conversion_rate"] = round((stats["vendidos"] / total) * 100, 2)
        
        return stats


# Instancia global
lead_manager = LeadManager()
