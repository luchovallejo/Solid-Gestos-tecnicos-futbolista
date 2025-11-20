# application/dtos/validar_gesto_dto.py
"""
DTOs para el caso de uso ValidarGesto
"""
from dataclasses import dataclass
from typing import List, Dict

@dataclass
class ValidarGestoInputDTO:
    """DTO de entrada para validación de gesto"""
    futbolista_id: int
    gesto_tecnico_id: int
    keypoints: List[Dict]
    timestamp: str

@dataclass
class ValidarGestoOutputDTO:
    """DTO de salida para validación de gesto"""
    ejecucion_id: int
    valido: bool
    precision: float
    mensaje: str
    tiempo_procesamiento_ms: int
    sugerencias: List[str]

# application/dtos/sesion_dto.py
"""
DTOs para gestión de sesiones
"""
from dataclasses import dataclass

@dataclass
class CrearSesionInputDTO:
    """DTO para crear sesión"""
    futbolista_id: int
    gesto_tecnico_id: int

@dataclass
class CrearSesionOutputDTO:
    """DTO de respuesta al crear sesión"""
    sesion_id: int
    mensaje: str
    puede_continuar: bool

# application/dtos/progreso_dto.py
"""
DTOs para consulta de progreso
"""
from dataclasses import dataclass
from typing import List, Dict

@dataclass
class ConsultarProgresoInputDTO:
    """DTO para consultar progreso"""
    futbolista_id: int

@dataclass
class ConsultarProgresoOutputDTO:
    """DTO con información de progreso"""
    futbolista_id: int
    nivel_habilidad: str
    efectividad_basica: float
    acceso_contenido_avanzado: bool
    progreso_sesiones: List[Dict]