# domain/entities/resultado_validacion.py
"""
Entidad ResultadoValidacion según documento (pág. 81)
US-005: Sistema debe validar gestos con ≥80% precisión (pág. 15)
"""
from domain.value_objects.precision import Precision
from typing import List, Dict
from datetime import datetime

class ResultadoValidacion:
    """
    Entidad que representa el resultado de validar un gesto
    RN04: Retroalimentación en ≤2 segundos (pág. 35)
    """
    def __init__(
        self,
        id: int,
        ejecucion_id: int,
        precision: Precision,
        puntuacion_potencia: float,
        puntuacion_tecnica: float,
        tiempo_procesamiento_ms: int
    ):
        self.id = id
        self.ejecucion_id = ejecucion_id
        self.precision = precision
        self.puntuacion_potencia = puntuacion_potencia
        self.puntuacion_tecnica = puntuacion_tecnica
        self.tiempo_procesamiento_ms = tiempo_procesamiento_ms
        self.timestamp_validacion = datetime.now()
        self._areas_mejora: List[str] = []
        
        # Calcular puntuación total
        self.puntuacion_total = self._calcular_puntuacion_total()
        
        # RN01: Gesto válido si precisión ≥ 80%
        self.es_valido = precision.es_valida_segun_criterio(80.0)
    
    @property
    def areas_mejora(self) -> List[str]:
        return self._areas_mejora.copy()
    
    def agregar_area_mejora(self, area: str) -> None:
        """Agrega un área específica que requiere mejora"""
        if area and area not in self._areas_mejora:
            self._areas_mejora.append(area)
    
    def cumple_tiempo_limite(self) -> bool:
        """
        RN04: Retroalimentación debe generarse en ≤2 segundos (pág. 35)
        """
        return self.tiempo_procesamiento_ms <= 2000
    
    def _calcular_puntuacion_total(self) -> float:
        """
        Calcula puntuación total ponderada
        Algoritmo según documento (pág. 15)
        """
        return (
            self.precision.valor * 0.4 +
            self.puntuacion_potencia * 0.3 +
            self.puntuacion_tecnica * 0.3
        )