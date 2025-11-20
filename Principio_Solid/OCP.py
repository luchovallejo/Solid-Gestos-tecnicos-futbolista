# ===================================
# ABSTRACCIÓN - Define el contrato
# ===================================
from abc import ABC, abstractmethod

class EstrategiaValidacionGesto(ABC):
    """
    Abstracción según documento: 
    "Algoritmos ML, cálculo de ángulos/fuerza/tiempo" (pág. 15)
    """
    @abstractmethod
    def validar(self, datos_sensor: dict) -> float:
        """Retorna precisión entre 0-100"""
        pass
    
    @abstractmethod
    def obtener_parametros_ideales(self) -> dict:
        """Parámetros de validación según documento (pág. 6)"""
        pass

# ===================================
# IMPLEMENTACIONES CONCRETAS - Una por tipo de gesto
# ===================================

class ValidadorPaseCorto(EstrategiaValidacionGesto):
    """
    RF01: Pase corto
    Criterios: Precisión, potencia, técnica adecuada
    """
    def validar(self, datos_sensor: dict) -> float:
        keypoints = datos_sensor['keypoints']
        
        # Cálculos específicos para pase corto
        angulo_pie = self._calcular_angulo_pie(keypoints)
        potencia = self._calcular_potencia(keypoints)
        precision_direccion = self._calcular_precision(keypoints)
        
        # Regla de negocio específica
        puntuacion = (
            self._evaluar_angulo(angulo_pie) * 0.4 +
            self._evaluar_potencia(potencia) * 0.3 +
            precision_direccion * 0.3
        )
        
        return puntuacion
    
    def obtener_parametros_ideales(self) -> dict:
        return {
            "angulo_ideal": 45.0,
            "margen_error": 5.0,
            "potencia_minima": 10.0,
            "potencia_maxima": 20.0
        }
    
    def _calcular_angulo_pie(self, keypoints):
        # Lógica específica con MediaPipe/OpenCV
        cadera = keypoints['hip_center']
        rodilla = keypoints['knee_right']
        tobillo = keypoints['ankle_right']
        return self._angulo_entre_puntos(cadera, rodilla, tobillo)
    
    def _evaluar_angulo(self, angulo: float) -> float:
        params = self.obtener_parametros_ideales()
        ideal = params['angulo_ideal']
        margen = params['margen_error']
        
        if abs(angulo - ideal) <= margen:
            return 100.0
        else:
            desviacion = abs(angulo - ideal)
            return max(0, 100 - (desviacion * 5))

class ValidadorTiroEmpeine(EstrategiaValidacionGesto):
    """
    RF02: Disparo con el empeine
    Criterios: Precisión, potencia, colocación
    """
    def validar(self, datos_sensor: dict) -> float:
        keypoints = datos_sensor['keypoints']
        
        # Cálculos específicos para tiro
        velocidad_balon = self._calcular_velocidad(keypoints)
        angulo_elevacion = self._calcular_elevacion(keypoints)
        impacto = self._evaluar_impacto(keypoints)
        
        puntuacion = (
            self._evaluar_velocidad(velocidad_balon) * 0.4 +
            self._evaluar_elevacion(angulo_elevacion) * 0.3 +
            impacto * 0.3
        )
        
        return puntuacion
    
    def obtener_parametros_ideales(self) -> dict:
        return {
            "velocidad_minima": 25.0,
            "angulo_elevacion_ideal": 15.0,
            "zona_impacto": "empeine_completo"
        }

class ValidadorRegateFinta(EstrategiaValidacionGesto):
    """
    RF03: Regate de fintas
    Criterios: Técnica, agilidad
    """
    def validar(self, datos_sensor: dict) -> float:
        keypoints = datos_sensor['keypoints']
        timeline = datos_sensor['timeline']
        
        # Cálculos específicos para regate
        cambios_direccion = self._contar_cambios_direccion(timeline)
        velocidad_ejecucion = self._calcular_velocidad_movimiento(keypoints)
        fluidez = self._evaluar_fluidez(timeline)
        
        puntuacion = (
            self._evaluar_cambios_direccion(cambios_direccion) * 0.4 +
            self._evaluar_velocidad(velocidad_ejecucion) * 0.3 +
            fluidez * 0.3
        )
        
        return puntuacion
    
    def obtener_parametros_ideales(self) -> dict:
        return {
            "cambios_minimos": 2,
            "tiempo_maximo": 1.5,  # segundos
            "amplitud_movimiento": 60.0  # cm
        }

class ValidadorControlBalon(EstrategiaValidacionGesto):
    """
    RF04: Control del balón
    Criterios: Recepción, amortiguación, dominio
    """
    def validar(self, datos_sensor: dict) -> float:
        keypoints = datos_sensor['keypoints']
        
        # Cálculos específicos para control
        absorcion_impacto = self._calcular_absorcion(keypoints)
        estabilidad = self._evaluar_estabilidad(keypoints)
        tiempo_control = self._calcular_tiempo_control(keypoints)
        
        puntuacion = (
            absorcion_impacto * 0.4 +
            estabilidad * 0.4 +
            self._evaluar_tiempo(tiempo_control) * 0.2
        )
        
        return puntuacion
    
    def obtener_parametros_ideales(self) -> dict:
        return {
            "tiempo_control_ideal": 0.3,  # segundos
            "estabilidad_minima": 80.0,
            "absorcion_minima": 70.0
        }

# ===================================
# SERVICIO - Cerrado para modificación, abierto para extensión
# ===================================
class ServicioProcesamiento:
    """
    Implementa ServicioProcesamiento del documento (pág. 74)
    Ahora CERRADO para modificación
    """
    def __init__(self):
        # Registro de estrategias
        self._estrategias: dict[str, EstrategiaValidacionGesto] = {}
        
        # Registrar estrategias predefinidas
        self._registrar_estrategias_default()
    
    def _registrar_estrategias_default(self):
        """Registro inicial según RF01-RF04"""
        self.registrar_estrategia("pase_corto", ValidadorPaseCorto())
        self.registrar_estrategia("pase_largo", ValidadorPaseCorto())  # Misma lógica
        self.registrar_estrategia("tiro_empeine", ValidadorTiroEmpeine())
        self.registrar_estrategia("regate_finta", ValidadorRegateFinta())
        self.registrar_estrategia("control_balon", ValidadorControlBalon())
    
    def registrar_estrategia(self, tipo_gesto: str, estrategia: EstrategiaValidacionGesto):
        """
        EXTENSIÓN: Agregar nuevos gestos SIN modificar esta clase
        Implementa OCP perfectamente
        """
        self._estrategias[tipo_gesto] = estrategia
    
    def analizar_gesto(self, tipo_gesto: str, datos_sensor: dict) -> dict:
        """
        US-005: Sistema debe validar gestos técnicos con ≥80% de precisión (pág. 15)
        RN01: Un gesto se considera válido si precisión ≥ 80%
        """
        if tipo_gesto not in self._estrategias:
            raise ValueError(f"Gesto '{tipo_gesto}' no soportado")
        
        # Delegar a la estrategia correspondiente
        estrategia = self._estrategias[tipo_gesto]
        precision = estrategia.validar(datos_sensor)
        
        # Aplicar regla de negocio RN01
        es_valido = precision >= 80.0
        
        return {
            "precision": precision,
            "valido": es_valido,
            "parametros_ideales": estrategia.obtener_parametros_ideales()
        }

# ===================================
# EXTENSIÓN SIN MODIFICACIÓN - Nuevo gesto
# ===================================

# ✅ Agregar "Regate de túnel" SIN modificar código existente
class ValidadorRegateTunel(EstrategiaValidacionGesto):
    """
    NUEVO: RF03 - Regate de túnel
    Se agrega SIN modificar ServicioProcesamiento
    """
    def validar(self, datos_sensor: dict) -> float:
        keypoints = datos_sensor['keypoints']
        
        # Lógica específica del regate de túnel
        apertura_piernas = self._calcular_apertura(keypoints)
        precision_paso = self._evaluar_precision_paso(keypoints)
        control_posterior = self._evaluar_control(keypoints)
        
        puntuacion = (
            apertura_piernas * 0.4 +
            precision_paso * 0.4 +
            control_posterior * 0.2
        )
        
        return puntuacion
    
    def obtener_parametros_ideales(self) -> dict:
        return {
            "apertura_piernas_minima": 40.0,  # cm
            "precision_paso": 95.0,
            "tiempo_ejecucion": 0.5  # segundos
        }

# ===================================
# USO - Extensión dinámica
# ===================================
def configurar_sistema():
    """
    Configuración del sistema según Sprint 2 (pág. 20)
    US-004: Captura gestos técnicos con precisión
    """
    servicio = ServicioProcesamiento()
    
    # ✅ EXTENSIÓN: Agregar nuevo gesto sin modificar ServicioProcesamiento
    servicio.registrar_estrategia("regate_tunel", ValidadorRegateTunel())
    
    # ✅ EXTENSIÓN: Agregar "tiro_volea" en el futuro
    # servicio.registrar_estrategia("tiro_volea", ValidadorTiroVolea())
    
    return servicio

# Uso
servicio = configurar_sistema()

# Validar pase corto
resultado_pase = servicio.analizar_gesto("pase_corto", {
    "keypoints": {...},
    "timestamp": "2025-01-15T10:00:00"
})

# Validar nuevo gesto sin modificar código
resultado_tunel = servicio.analizar_gesto("regate_tunel", {
    "keypoints": {...}
})