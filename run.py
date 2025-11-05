import sys
from pathlib import Path

# Agregar el directorio raíz al path
root_dir = Path(__file__).parent
sys.path.insert(0, str(root_dir))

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