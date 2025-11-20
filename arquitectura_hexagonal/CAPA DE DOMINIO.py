# domain/entities/futbolista.py
"""
Entidad Futbolista según documento (pág. 72-73)
Implementa US-001: Como futbolista, quiero registrarme (pág. 14)
"""
from datetime import datetime
from typing import List, Optional

class Futbolista:
    """
    Entidad raíz - Representa un futbolista en el sistema
    Reglas de negocio: RN02, RN05, RN06, RN07
    """
    def __init__(
        self,
        id: int,
        nombre: str,
        email: str,
        nivel_habilidad: str = "principiante",
        efectividad_basica: float = 0.0
    ):
        self.id = id
        self.nombre = nombre
        self.email = email
        self._nivel_habilidad = nivel_habilidad
        self._efectividad_basica = efectividad_basica
        self._acceso_contenido_avanzado = False
        self._sesiones_consecutivas_mismo_gesto: dict = {}
        self._ultima_fecha_entrenamiento: Optional[datetime] = None
    
    @property
    def nivel_habilidad(self) -> str:
        return self._nivel_habilidad
    
    @property
    def efectividad_basica(self) -> float:
        return self._efectividad_basica
    
    @property
    def acceso_contenido_avanzado(self) -> bool:
        return self._acceso_contenido_avanzado
    
    def actualizar_efectividad(self, nueva_efectividad: float) -> None:
        """
        RN02: Acceso a contenido avanzado requiere 70% efectividad (pág. 34)
        """
        if not 0 <= nueva_efectividad <= 100:
            raise ValueError("Efectividad debe estar entre 0 y 100")
        
        self._efectividad_basica = nueva_efectividad
        
        # Aplicar regla de negocio RN02
        self._acceso_contenido_avanzado = self._efectividad_basica >= 70.0
        
        # Actualizar nivel según progreso
        self._actualizar_nivel_habilidad()
    
    def puede_iniciar_sesion(self, gesto_id: int) -> bool:
        """
        RN05: No más de 3 sesiones consecutivas sin descanso (pág. 35)
        """
        sesiones_consecutivas = self._sesiones_consecutivas_mismo_gesto.get(gesto_id, 0)
        
        if sesiones_consecutivas >= 3:
            # Verificar si han pasado 10 minutos
            if self._ultima_fecha_entrenamiento:
                tiempo_transcurrido = datetime.now() - self._ultima_fecha_entrenamiento
                if tiempo_transcurrido.total_seconds() < 600:  # 10 minutos
                    return False
            
            # Resetear contador si pasó el tiempo
            self._sesiones_consecutivas_mismo_gesto[gesto_id] = 0
        
        return True
    
    def registrar_sesion_completada(self, gesto_id: int) -> None:
        """Registra que se completó una sesión de entrenamiento"""
        if gesto_id not in self._sesiones_consecutivas_mismo_gesto:
            self._sesiones_consecutivas_mismo_gesto[gesto_id] = 0
        
        self._sesiones_consecutivas_mismo_gesto[gesto_id] += 1
        self._ultima_fecha_entrenamiento = datetime.now()
    
    def resetear_contador_sesiones(self, gesto_id: int) -> None:
        """Resetea el contador cuando cambia de gesto o descansa"""
        self._sesiones_consecutivas_mismo_gesto[gesto_id] = 0
    
    def _actualizar_nivel_habilidad(self) -> None:
        """
        RN07: Interfaz adaptativa según nivel (pág. 35)
        Actualiza nivel basado en efectividad
        """
        if self._efectividad_basica >= 85.0:
            self._nivel_habilidad = "avanzado"
        elif self._efectividad_basica >= 70.0:
            self._nivel_habilidad = "intermedio"
        else:
            self._nivel_habilidad = "principiante"
    
    def puede_acceder_gesto(self, gesto: 'GestoTecnico') -> bool:
        """
        RN02 + RN14: Control de acceso según nivel y suscripción
        """
        if gesto.dificultad == "basico":
            return True
        
        if gesto.dificultad == "intermedio":
            return self._efectividad_basica >= 70.0
        
        if gesto.dificultad == "avanzado":
            return self._acceso_contenido_avanzado and self._efectividad_basica >= 85.0
        
        return False

# domain/entities/gesto_tecnico.py
"""
Entidad GestoTecnico según documento (pág. 5-7)
Implementa RF01-RF04: Pases, Tiros, Regates, Control del balón
"""
class GestoTecnico:
    """
    Entidad que representa un gesto técnico del fútbol
    """
    def __init__(
        self,
        id: int,
        nombre: str,
        categoria: str,
        dificultad: str,
        precision_minima: float = 80.0,
        requiere_suscripcion: bool = False
    ):
        self.id = id
        self.nombre = nombre
        self.categoria = categoria  # "Pases", "Tiros", "Regates", "Control"
        self.dificultad = dificultad  # "basico", "intermedio", "avanzado"
        self._precision_minima = precision_minima
        self.requiere_suscripcion = requiere_suscripcion
        self.parametros_validacion = []
    
    @property
    def precision_minima(self) -> float:
        """RN01: Gesto válido si precisión ≥80% (pág. 34)"""
        return self._precision_minima
    
    def validar_precision(self, precision_obtenida: float) -> bool:
        """
        RN01: Un gesto se considera válido si precisión ≥ 80%
        """
        return precision_obtenida >= self._precision_minima
    
    def agregar_parametro_validacion(self, parametro: 'ParametroValidacion') -> None:
        """Agrega parámetros ideales para validación"""
        self.parametros_validacion.append(parametro)

# domain/entities/sesion_entrenamiento.py
"""
Entidad SesionEntrenamiento según documento (pág. 73)
"""
from datetime import datetime
from typing import List

class SesionEntrenamiento:
    """
    Entidad agregada - Representa una sesión de entrenamiento
    RN06: Almacenar mínimo últimas 5 sesiones (pág. 35)
    """
    def __init__(
        self,
        id: int,
        futbolista_id: int,
        gesto_tecnico_id: int,
        fecha_inicio: datetime
    ):
        self.id = id
        self.futbolista_id = futbolista_id
        self.gesto_tecnico_id = gesto_tecnico_id
        self.fecha_inicio = fecha_inicio
        self.fecha_fin: Optional[datetime] = None
        self._estado = "iniciada"
        self._ejecuciones: List['EjecucionGesto'] = []
        self._promedio_precision: float = 0.0
    
    @property
    def estado(self) -> str:
        return self._estado
    
    @property
    def ejecuciones(self) -> List['EjecucionGesto']:
        return self._ejecuciones.copy()
    
    @property
    def promedio_precision(self) -> float:
        return self._promedio_precision
    
    def agregar_ejecucion(self, ejecucion: 'EjecucionGesto') -> None:
        """Agrega una ejecución de gesto a la sesión"""
        if self._estado != "iniciada":
            raise ValueError("No se pueden agregar ejecuciones a una sesión finalizada")
        
        self._ejecuciones.append(ejecucion)
        self._recalcular_promedio()
    
    def finalizar(self) -> None:
        """
        Finaliza la sesión de entrenamiento
        RF06: Registrar progreso (pág. 6)
        """
        if self._estado != "iniciada":
            raise ValueError("La sesión ya fue finalizada")
        
        self.fecha_fin = datetime.now()
        self._estado = "finalizada"
        self._recalcular_promedio()
    
    def pausar(self) -> None:
        """Pausa la sesión temporalmente"""
        if self._estado == "iniciada":
            self._estado = "pausada"
    
    def reanudar(self) -> None:
        """Reanuda una sesión pausada"""
        if self._estado == "pausada":
            self._estado = "iniciada"
    
    def calcular_duracion_segundos(self) -> int:
        """Calcula la duración de la sesión en segundos"""
        if self.fecha_fin is None:
            return 0
        
        duracion = self.fecha_fin - self.fecha_inicio
        return int(duracion.total_seconds())
    
    def requiere_descanso(self) -> bool:
        """
        RN05: Sistema debe sugerir descanso tras 3 sesiones (pág. 35)
        Esta validación se hace a nivel de Futbolista
        """
        return False  # Se valida en Futbolista
    
    def _recalcular_promedio(self) -> None:
        """Recalcula el promedio de precisión de todas las ejecuciones"""
        if not self._ejecuciones:
            self._promedio_precision = 0.0
            return
        
        total_precision = sum(
            ej.resultado_validacion.precision.valor
            for ej in self._ejecuciones
            if ej.resultado_validacion is not None
        )
        
        self._promedio_precision = total_precision / len(self._ejecuciones)

# domain/entities/ejecucion_gesto.py
"""
Entidad EjecucionGesto según documento (pág. 73-74)
US-004: Captura de gestos técnicos (pág. 15)
"""
from datetime import datetime
from typing import List, Dict, Optional

class EjecucionGesto:
    """
    Entidad que representa un intento de ejecución de un gesto
    """
    def __init__(
        self,
        id: int,
        sesion_id: int,
        gesto_tecnico: GestoTecnico,
        keypoints: List[Dict],
        timestamp_inicio: datetime
    ):
        self.id = id
        self.sesion_id = sesion_id
        self.gesto_tecnico = gesto_tecnico
        self.keypoints = keypoints
        self.timestamp_inicio = timestamp_inicio
        self.timestamp_fin: Optional[datetime] = None
        self._resultado_validacion: Optional['ResultadoValidacion'] = None
        self._estado = "pendiente"  # "pendiente", "valido", "invalido"
    
    @property
    def estado(self) -> str:
        return self._estado
    
    @property
    def resultado_validacion(self) -> Optional['ResultadoValidacion']:
        return self._resultado_validacion
    
    def establecer_resultado(self, resultado: 'ResultadoValidacion') -> None:
        """
        Establece el resultado de validación y actualiza el estado
        RN01: Gesto válido si precisión ≥ 80%
        """
        self._resultado_validacion = resultado
        self.timestamp_fin = datetime.now()
        
        # Actualizar estado según validación
        if resultado.es_valido:
            self._estado = "valido"
        else:
            self._estado = "invalido"
    
    def calcular_duracion_ms(self) -> int:
        """Calcula duración de la ejecución en milisegundos"""
        if self.timestamp_fin is None:
            return 0
        
        duracion = self.timestamp_fin - self.timestamp_inicio
        return int(duracion.total_seconds() * 1000)