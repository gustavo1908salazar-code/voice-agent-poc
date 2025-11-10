# 🎯 Dashboard Manager - Call Center IA

Dashboard de gestión de proyecto para el Call Center con agentes IA.

## 📋 Descripción

Este dashboard permite al Project Manager gestionar tres equipos del proyecto:
- **Equipo IA** 🤖: Encargado de modelos LLM, prompts, y optimización de IA
- **Equipo Ventas** 💼: Gestión de leads, conversiones, y seguimientos
- **Equipo Admin** ⚙️: Infraestructura, seguridad, y operaciones del sistema

## 🚀 Instalación y Acceso

### 1. Inicializar el archivo de datos

Si es la primera vez que usas el dashboard, copia el template de datos:

```bash
cp data/dashboard_teams.template.json data/dashboard_teams.json
```

### 2. Iniciar el servidor

```bash
python run.py
```

### 3. Acceder al dashboard

Una vez iniciado el servidor, accede al dashboard en:

```
http://localhost:8000/api/v1/dashboard
```

## 📊 Características

### 1. **Métricas Generales**
Visualización en tiempo real de:
- Total de llamadas del mes
- Satisfacción del cliente
- Revenue mensual
- Crecimiento mensual

### 2. **Gestión de Equipos**
Cada equipo tiene:
- **Tareas Rutinarias**: Lista de tareas diarias, semanales y mensuales
- **Progreso Visual**: Barra de progreso con porcentaje de completitud
- **Métricas del Equipo**: KPIs específicos de cada equipo
- **Prioridades**: Tareas marcadas como alta, media o baja prioridad

#### Tareas Pre-cargadas:

**Equipo IA**:
- Monitorear precisión de modelos LLM (Diaria)
- Optimizar prompts del agente de ventas (Semanal)
- Revisar logs de errores de reconocimiento (Diaria)
- Actualizar base de conocimiento de productos (Semanal)
- Testing de nuevos modelos TTS (Mensual)
- Backup de modelos y configuraciones (Semanal)

**Equipo Ventas**:
- Revisar leads del día (Diaria)
- Seguimiento de llamadas pendientes (Diaria)
- Actualizar estado de leads en CRM (Diaria)
- Reportar conversiones semanales (Semanal)
- Revisar objeciones comunes (Semanal)
- Coordinar citas agendadas (Diaria)
- Actualizar precios y promociones (Semanal)

**Equipo Admin**:
- Monitorear salud del sistema (Diaria)
- Revisar costos de APIs (Diaria)
- Backup de bases de datos (Diaria)
- Actualizar certificados SSL (Mensual)
- Revisar seguridad y accesos (Semanal)
- Actualizar dependencias del sistema (Mensual)
- Limpiar logs antiguos (Mensual)
- Generar reporte de incidentes (Semanal)

### 3. **Planeación Estratégica**
Sección exclusiva para el Project Manager:
- **Visión del Proyecto**: Define la visión a largo plazo
- **Objetivos del Trimestre**: Lista de objetivos principales
- **Proyectos Especiales**: Iniciativas estratégicas en curso
- **Notas del Manager**: Espacio para recordatorios y decisiones importantes

## 🔧 Funcionalidades

### Marcar Tareas como Completadas
Haz clic en cualquier tarea para marcarla como completada/pendiente. El estado se guarda automáticamente.

### Agregar Objetivos y Proyectos
1. Escribe el objetivo o proyecto en el campo de texto
2. Haz clic en "+ Agregar"
3. Los elementos se agregan a la lista
4. Usa el botón "✕" para eliminar elementos

### Guardar Planeación Estratégica
1. Completa los campos de visión y notas
2. Agrega objetivos y proyectos
3. Haz clic en "💾 Guardar Planeación"
4. La información se guarda en el archivo `data/dashboard_teams.json`

### Actualizar Datos
Haz clic en el botón "🔄 Actualizar" en el header para recargar todos los datos del dashboard.

## 📁 Archivos del Dashboard

```
voice-agent-poc/
├── data/
│   └── dashboard_teams.json        # Datos de equipos y planeación
├── src/
│   └── api/
│       └── dashboard_routes.py     # Endpoints API del dashboard
├── static/
│   └── dashboard.html              # Interfaz web del dashboard
└── DASHBOARD_README.md             # Esta documentación
```

## 🔗 API Endpoints

### Obtener todos los datos
```
GET /api/v1/dashboard/data
```

### Obtener equipos
```
GET /api/v1/dashboard/equipos
GET /api/v1/dashboard/equipos/{equipo_id}
GET /api/v1/dashboard/equipos/{equipo_id}/tareas
```

### Actualizar tarea
```
PUT /api/v1/dashboard/equipos/{equipo_id}/tareas/{tarea_id}
Body: { "completado": true }
```

### Planeación estratégica
```
GET /api/v1/dashboard/planeacion
PUT /api/v1/dashboard/planeacion
```

### Métricas
```
GET /api/v1/dashboard/metricas
GET /api/v1/dashboard/resumen
```

## 🎨 Personalización

### Cambiar colores de equipos
Edita `data/dashboard_teams.json`:
```json
{
  "equipos": {
    "ia": {
      "color": "#4F46E5",  // Cambia este valor
      ...
    }
  }
}
```

### Agregar nuevas tareas rutinarias
Edita `data/dashboard_teams.json` y agrega tareas al array `tareas_rutinarias`:
```json
{
  "id": "ia-7",
  "titulo": "Nueva tarea",
  "descripcion": "Descripción de la tarea",
  "frecuencia": "Diaria",
  "responsable": "Equipo IA",
  "completado": false,
  "prioridad": "media"
}
```

## 💡 Mejores Prácticas

1. **Revisión Diaria**: Revisa el dashboard cada mañana para ver el progreso
2. **Actualización de Tareas**: Marca las tareas como completadas al final del día
3. **Planeación Semanal**: Actualiza objetivos y proyectos cada lunes
4. **Métricas**: Monitorea las métricas de cada equipo para identificar áreas de mejora
5. **Documentación**: Usa la sección de notas del manager para documentar decisiones importantes

## 🔮 Futuras Mejoras

- [ ] Notificaciones push para tareas pendientes
- [ ] Gráficos de tendencias históricas
- [ ] Integración con calendario para reuniones
- [ ] Export de reportes en PDF
- [ ] Dashboard móvil responsivo mejorado
- [ ] Chat en tiempo real entre equipos
- [ ] Integración con sistemas de ticketing

## 📞 Soporte

Para preguntas o problemas con el dashboard, contacta al equipo de desarrollo.

---

**Última actualización**: 2025-11-10
**Versión**: 1.0.0
