"""
Gestor de catálogo de productos para ventas
"""
import json
from pathlib import Path
from typing import Dict, Any, List, Optional


class ProductManager:
    """Administra catálogo de productos"""
    
    def __init__(self, filepath: str = "data/products.json"):
        self.filepath = Path(filepath)
        self.filepath.parent.mkdir(exist_ok=True)
        self._ensure_file_exists()
    
    def _ensure_file_exists(self):
        """Crea el archivo si no existe"""
        if not self.filepath.exists():
            self.filepath.write_text(json.dumps({"products": []}, indent=2))
    
    def _load_products(self) -> Dict[str, Any]:
        """Carga productos desde JSON"""
        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {"products": []}
    
    def get_product(self, product_id: str) -> Optional[Dict[str, Any]]:
        """Obtiene un producto por ID"""
        data = self._load_products()
        for product in data["products"]:
            if product["id"] == product_id:
                return product
        return None
    
    def get_all_products(self) -> List[Dict[str, Any]]:
        """Obtiene todos los productos"""
        data = self._load_products()
        return data.get("products", [])
    
    def get_products_by_category(self, category: str) -> List[Dict[str, Any]]:
        """Obtiene productos por categoría"""
        data = self._load_products()
        return [p for p in data["products"] if p.get("category") == category]
    
    def get_products_with_promotion(self) -> List[Dict[str, Any]]:
        """Obtiene productos con promoción activa"""
        data = self._load_products()
        return [p for p in data["products"] if p.get("promotion", {}).get("active", False)]
    
    def format_product_pitch(self, product_id: str, include_promotion: bool = True) -> str:
        """
        Genera un pitch de ventas para el producto
        
        Args:
            product_id: ID del producto
            include_promotion: Si incluir información de promoción
        
        Returns:
            Texto formateado para que el agente use
        """
        product = self.get_product(product_id)
        if not product:
            return ""
        
        pitch = f"Te quiero contar sobre {product['name']}. "
        pitch += f"{product['description']}. "
        
        # Beneficios principales
        if len(product['benefits']) > 0:
            pitch += "Mirá los beneficios principales: "
            pitch += ", ".join(product['benefits'][:3])
            pitch += ". "
        
        # Precio
        price_formatted = f"${product['price']:,}".replace(",", ".")
        pitch += f"El valor de inversión es de {price_formatted} pesos. "
        
        # Promoción
        if include_promotion and product.get('promotion', {}).get('active'):
            promo = product['promotion']
            if promo.get('discount'):
                pitch += f"Y dale, {promo.get('urgency', '')}. "
        
        return pitch
    
    def get_objection_response(self, product_id: str, objection_type: str) -> Optional[str]:
        """
        Obtiene respuesta preparada para una objeción
        
        Args:
            product_id: ID del producto
            objection_type: Tipo de objeción (precio, tiempo, duda, etc.)
        
        Returns:
            Respuesta preparada o None
        """
        product = self.get_product(product_id)
        if not product:
            return None
        
        return product.get('objections_responses', {}).get(objection_type)


# Instancia global
product_manager = ProductManager()
