import sys
from pathlib import Path
from dotenv import load_dotenv

# Agregar el directorio raíz al path
root_dir = Path(__file__).parent
sys.path.insert(0, str(root_dir))

# Cargar variables de entorno ANTES de importar módulos
load_dotenv()

# Ahora sí importar y correr
import uvicorn
from src.main import app
from config.settings import settings

if __name__ == "__main__":
    uvicorn.run(
        "src.main:app",  # String en lugar de objeto
        host=settings.host,
        port=settings.port,
        reload=True
    )