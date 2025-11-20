# domain/value_objects/precision.py
"""
Value Object para Precision
Inmutable y con validaciones de dominio
"""
class Precision:
    """
    Value Object que representa la precisión de un gesto
    RN01: Precisión debe ser ≥ 80% para ser válido (pág. 34)
    """
    def __init__(self, valor: float):
        if not isinstance(valor, (int, float)):
            raise TypeError("Precisión debe ser numérica")
        
        if not 0 <= valor <= 100:
            raise ValueError("Precisión debe estar entre 0 y 100")
        
        self._valor = round(float(valor), 2)
    
    @property
    def valor(self) -> float:
        return self._valor
    
    def es_valida_segun_criterio(self, criterio_minimo: float = 80.0) -> bool:
        """
        RN01: Validación según criterio mínimo
        Por defecto 80% según documento
        """
        return self._valor >= criterio_minimo
    
    def __eq__(self, other) -> bool:
        if not isinstance(other, Precision):
            return False
        return self._valor == other._valor
    
    def __hash__(self) -> int:
        return hash(self._valor)
    
    def __str__(self) -> str:
        return f"{self._valor}%"
    
    def __repr__(self) -> str:
        return f"Precision({self._valor})"

# domain/value_objects/nivel_habilidad.py
"""
Value Object para Nivel de Habilidad
"""
from enum import Enum

class NivelHabilidad(Enum):
    """
    RN07: Interfaz adaptativa según nivel (pág. 35-36)
    """
    PRINCIPIANTE = "principiante"
    INTERMEDIO = "intermedio"
    AVANZADO = "avanzado"
    
    @classmethod
    def desde_efectividad(cls, efectividad: float) -> 'NivelHabilidad':
        """Determina nivel según efectividad"""
        if efectividad >= 85.0:
            return cls.AVANZADO
        elif efectividad >= 70.0:
            return cls.INTERMEDIO
        else:
            return cls.PRINCIPIANTE
    
    def puede_acceder_dificultad(self, dificultad: str) -> bool:
        """Determina si este nivel puede acceder a cierta dificultad"""
        if dificultad == "basico":
            return True
        elif dificultad == "intermedio":
            return self in [NivelHabilidad.INTERMEDIO, NivelHabilidad.AVANZADO]
        elif dificultad == "avanzado":
            return self == NivelHabilidad.AVANZADO
        return False

# domain/value_objects/email.py
"""
Value Object para Email
"""
import re

class Email:
    """Value Object para email con validación"""
    EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
    
    def __init__(self, valor: str):
        if not isinstance(valor, str):
            raise TypeError("Email debe ser string")
        
        valor = valor.strip().lower()
        
        if not self.EMAIL_REGEX.match(valor):
            raise ValueError(f"Email inválido: {valor}")
        
        self._valor = valor
    
    @property
    def valor(self) -> str:
        return self._valor
    
    def __eq__(self, other) -> bool:
        if not isinstance(other, Email):
            return False
        return self._valor == other._valor
    
    def __hash__(self) -> int:
        return hash(self._valor)
    
    def __str__(self) -> str:
        return self._valor