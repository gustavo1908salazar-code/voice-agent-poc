"""
Dashboard Routes - Project Manager Dashboard
Endpoints para gestionar equipos, tareas y métricas del proyecto
"""

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import json
import os
from pathlib import Path

router = APIRouter(prefix="/api/v1/dashboard", tags=["dashboard"])

# Path to dashboard data
DASHBOARD_DATA_PATH = Path(__file__).parent.parent.parent / "data" / "dashboard_teams.json"
DASHBOARD_HTML_PATH = Path(__file__).parent.parent.parent / "static" / "dashboard.html"


class Tarea(BaseModel):
    id: str
    titulo: str
    descripcion: str
    frecuencia: str
    responsable: str
    completado: bool
    prioridad: str


class UpdateTareaRequest(BaseModel):
    completado: bool


class PlaneacionEstrategica(BaseModel):
    vision: str
    objetivos_trimestre: List[str]
    proyectos_especiales: List[str]
    notas_manager: str


def load_dashboard_data() -> Dict[str, Any]:
    """Load dashboard data from JSON file"""
    try:
        with open(DASHBOARD_DATA_PATH, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        raise HTTPException(status_code=500, detail="Dashboard data file not found")
    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail="Invalid dashboard data format")


def save_dashboard_data(data: Dict[str, Any]):
    """Save dashboard data to JSON file"""
    with open(DASHBOARD_DATA_PATH, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


@router.get("/")
async def get_dashboard_page():
    """Serve the dashboard HTML page"""
    if not DASHBOARD_HTML_PATH.exists():
        raise HTTPException(status_code=404, detail="Dashboard page not found")
    return FileResponse(DASHBOARD_HTML_PATH)


@router.get("/data")
async def get_dashboard_data():
    """Get all dashboard data including teams, tasks, and metrics"""
    return load_dashboard_data()


@router.get("/equipos")
async def get_equipos():
    """Get all teams information"""
    data = load_dashboard_data()
    return data.get("equipos", {})


@router.get("/equipos/{equipo_id}")
async def get_equipo(equipo_id: str):
    """Get specific team information (ia, ventas, admin)"""
    data = load_dashboard_data()
    equipos = data.get("equipos", {})

    if equipo_id not in equipos:
        raise HTTPException(status_code=404, detail=f"Equipo '{equipo_id}' no encontrado")

    return equipos[equipo_id]


@router.get("/equipos/{equipo_id}/tareas")
async def get_tareas_equipo(equipo_id: str):
    """Get all tasks for a specific team"""
    data = load_dashboard_data()
    equipos = data.get("equipos", {})

    if equipo_id not in equipos:
        raise HTTPException(status_code=404, detail=f"Equipo '{equipo_id}' no encontrado")

    return equipos[equipo_id].get("tareas_rutinarias", [])


@router.put("/equipos/{equipo_id}/tareas/{tarea_id}")
async def update_tarea(equipo_id: str, tarea_id: str, request: UpdateTareaRequest):
    """Update task completion status"""
    data = load_dashboard_data()
    equipos = data.get("equipos", {})

    if equipo_id not in equipos:
        raise HTTPException(status_code=404, detail=f"Equipo '{equipo_id}' no encontrado")

    tareas = equipos[equipo_id].get("tareas_rutinarias", [])
    tarea_found = False

    for tarea in tareas:
        if tarea["id"] == tarea_id:
            tarea["completado"] = request.completado
            tarea_found = True
            break

    if not tarea_found:
        raise HTTPException(status_code=404, detail=f"Tarea '{tarea_id}' no encontrada")

    save_dashboard_data(data)
    return {"message": "Tarea actualizada exitosamente", "tarea_id": tarea_id, "completado": request.completado}


@router.get("/planeacion")
async def get_planeacion_estrategica():
    """Get strategic planning section"""
    data = load_dashboard_data()
    return data.get("planeacion_estrategica", {})


@router.put("/planeacion")
async def update_planeacion_estrategica(planeacion: PlaneacionEstrategica):
    """Update strategic planning section"""
    data = load_dashboard_data()
    data["planeacion_estrategica"] = planeacion.dict()
    save_dashboard_data(data)
    return {"message": "Planeación estratégica actualizada exitosamente"}


@router.get("/metricas")
async def get_metricas_generales():
    """Get general project metrics"""
    data = load_dashboard_data()
    return data.get("metricas_generales", {})


@router.get("/resumen")
async def get_resumen_equipos():
    """Get summary of all teams with task completion rates"""
    data = load_dashboard_data()
    equipos = data.get("equipos", {})
    resumen = {}

    for equipo_id, equipo_data in equipos.items():
        tareas = equipo_data.get("tareas_rutinarias", [])
        total_tareas = len(tareas)
        tareas_completadas = sum(1 for t in tareas if t.get("completado", False))

        resumen[equipo_id] = {
            "nombre": equipo_data.get("nombre", ""),
            "color": equipo_data.get("color", ""),
            "icono": equipo_data.get("icono", ""),
            "total_tareas": total_tareas,
            "tareas_completadas": tareas_completadas,
            "porcentaje_completado": round((tareas_completadas / total_tareas * 100) if total_tareas > 0 else 0, 1),
            "metricas": equipo_data.get("metricas", {})
        }

    return resumen
