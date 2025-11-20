# ===================================
# INTERFACES SEGREGADAS - Específicas y cohesivas
# ===================================

from abc import ABC, abstractmethod


class ExtractorKeypoints(ABC):
    """
    Interface específica para extracción de keypoints
    Implementa integración OpenCV/MediaPipe (documento pág. 15)
    """
    @abstractmethod
    def extraer_keypoints(self, video_stream: bytes) -> list[dict]:
        """
        US-004: Captura de gestos técnicos con precisión (pág. 15)
        Retorna: [{"joint": "hip_center", "x": 0.5, "y": 1.2, "z": 2.1, "confidence": 0.95}, ...]
        """
        pass

class CalculadorMetricas(ABC):
    """
    Interface específica para cálculo de métricas
    """
    @abstractmethod
    def calcular_angulos(self, keypoints: list[dict]) -> dict:
        """Calcula ángulos entre articulaciones"""
        pass
    
    @abstractmethod
    def calcular_velocidad(self, keypoints: list[dict], timeline: list) -> float:
        """Calcula velocidad del movimiento"""
        pass
    
    @abstractmethod
    def calcular_fuerza(self, keypoints: list[dict]) -> float:
        """Estima fuerza del gesto"""
        pass

class ValidadorPrecision(ABC):
    """
    Interface específica para validación
    """
    @abstractmethod
    def validar_gesto(self, metricas: dict, gesto_tipo: str) -> float:
        """
        RN01: Validación de gestos con ≥80% precisión (pág. 34)
        Retorna: Precisión entre 0-100
        """
        pass

class GeneradorRetroalimentacion(ABC):
    """
    Interface específica para retroalimentación
    """
    @abstractmethod
    def generar_mensaje(self, precision: float, es_valido: bool) -> str:
        """
        RF05: Retroalimentación visual y auditiva (pág. 6)
        """
        pass
    
    @abstractmethod
    def generar_sugerencias(self, metricas: dict, parametros_ideales: dict) -> list[str]:
        """Genera sugerencias específicas de mejora"""
        pass

class NotificadorTiempoReal(ABC):
    """
    Interface específica para notificaciones WebSocket
    """
    @abstractmethod
    def enviar_retroalimentacion(self, usuario_id: int, mensaje: dict) -> None:
        """
        RN04: Retroalimentación en ≤2 segundos (pág. 35)
        US-006: Recibir retroalimentación en ≤2s (pág. 15)
        """
        pass

class RepositorioResultados(ABC):
    """
    Interface específica para persistencia
    """
    @abstractmethod
    def guardar_ejecucion(self, ejecucion: dict) -> int:
        """
        Almacena resultado en PostgreSQL (pág. 42)
        Retorna: ID de ejecución guardada
        """
        pass
    
    @abstractmethod
    def guardar_metricas(self, sesion_id: int, metricas: dict) -> None:
        """
        Almacena métricas en InfluxDB (pág. 47)
        """
        pass

class GeneradorEstadisticas(ABC):
    """
    Interface específica para estadísticas
    """
    @abstractmethod
    def calcular_progreso(self, futbolista_id: int) -> dict:
        """
        RF06: Seguimiento del progreso (pág. 6)
        RN06: Almacenar mínimo últimas 5 sesiones (pág. 35)
        """
        pass

# ===================================
# IMPLEMENTACIONES ESPECÍFICAS - Solo lo necesario
# ===================================

class OpenCVExtractor(ExtractorKeypoints):
    """
    Implementación con OpenCV/MediaPipe
    Solo implementa extracción de keypoints
    """
    def __init__(self):
        import mediapipe as mp
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose()
    
    def extraer_keypoints(self, video_stream: bytes) -> list[dict]:
        """
        Implementa US-004: Integración OpenCV/MediaPipe (pág. 15)
        """
        import cv2
        import numpy as np
        
        # Convertir bytes a frame
        nparr = np.frombuffer(video_stream, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        # Procesar con MediaPipe
        results = self.pose.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        
        if not results.pose_landmarks:
            return []
        
        # Extraer keypoints
        keypoints = []
        for idx, landmark in enumerate(results.pose_landmarks.landmark):
            keypoints.append({
                "joint": self._get_joint_name(idx),
                "x": landmark.x,
                "y": landmark.y,
                "z": landmark.z,
                "confidence": landmark.visibility
            })
        
        return keypoints
    
    def _get_joint_name(self, idx: int) -> str:
        joint_names = {
            0: "nose", 11: "left_shoulder", 12: "right_shoulder",
            23: "left_hip", 24: "right_hip", 25: "left_knee",
            26: "right_knee", 27: "left_ankle", 28: "right_ankle"
        }
        return joint_names.get(idx, f"joint_{idx}")

class CalculadorMetricasImpl(CalculadorMetricas):
    """
    Implementación de cálculos matemáticos
    Solo implementa cálculos de métricas
    """
    def calcular_angulos(self, keypoints: list[dict]) -> dict:
        """
        Calcula ángulos corporales según algoritmos ML (pág. 15)
        """
        import numpy as np
        
        # Obtener puntos relevantes
        cadera = self._get_point(keypoints, "left_hip")
        rodilla = self._get_point(keypoints, "left_knee")
        tobillo = self._get_point(keypoints, "left_ankle")
        
        # Calcular ángulo de rodilla
        angulo_rodilla = self._calcular_angulo_3_puntos(cadera, rodilla, tobillo)
        
        return {
            "angulo_rodilla_izq": angulo_rodilla,
            "angulo_rodilla_der": self._calcular_angulo_derecho(keypoints)
        }
    
    def calcular_velocidad(self, keypoints: list[dict], timeline: list) -> float:
        """Calcula velocidad del movimiento"""
        # Lógica de cálculo
        return 15.5  # m/s
    
    def calcular_fuerza(self, keypoints: list[dict]) -> float:
        """Estima fuerza del gesto"""
        # Lógica de estimación
        return 75.0  # N
    
    def _get_point(self, keypoints: list[dict], joint_name: str) -> tuple:
        for kp in keypoints:
            if kp['joint'] == joint_name:
                return (kp['x'], kp['y'], kp['z'])
        return (0, 0, 0)
    
    def _calcular_angulo_3_puntos(self, p1, p2, p3) -> float:
        import numpy as np
        vector1 = np.array([p1[0] - p2[0], p1[1] - p2[1]])
        vector2 = np.array([p3[0] - p2[0], p3[1] - p2[1]])
        cos_angle = np.dot(vector1, vector2) / (np.linalg.norm(vector1) * np.linalg.norm(vector2))
        return np.degrees(np.arccos(cos_angle))
    
    def _calcular_angulo_derecho(self, keypoints) -> float:
        # Similar para pierna derecha
        return 88.0

class ValidadorPrecisionML(ValidadorPrecision):
    """
    Implementación con algoritmos ML
    Solo implementa validación
    """
    def __init__(self):
        # Cargar modelo ML entrenado
        self.modelo = self._cargar_modelo()
    
    def validar_gesto(self, metricas: dict, gesto_tipo: str) -> float:
        """
        US-005: Validar gestos con ≥80% precisión (pág. 15)
        RN01: Gesto válido si precisión ≥ 80% (pág. 34)
        """
        # Normalizar métricas
        features = self._preparar_features(metricas)
        
        # Predecir con modelo ML
        precision = self.modelo.predict([features])[0]
        
        # Asegurar rango 0-100
        return max(0.0, min(100.0, precision))
    
    def _cargar_modelo(self):
        # Cargar desde AWS S3 (pág. 69)
        import joblib
        return joblib.load('modelo_validacion_gestos.pkl')
    
    def _preparar_features(self, metricas: dict) -> list:
        return [
            metricas.get('angulo_rodilla_izq', 0),
            metricas.get('angulo_rodilla_der', 0),
            metricas.get('velocidad', 0),
            metricas.get('fuerza', 0)
        ]

class GeneradorRetroalimentacionImpl(GeneradorRetroalimentacion):
    """
    Implementación de generación de mensajes
    Solo implementa retroalimentación
    """
    def generar_mensaje(self, precision: float, es_valido: bool) -> str:
        """
        RF05: Retroalimentación visual y auditiva (pág. 6)
        """
        if precision >= 90:
            return "¡Excelente ejecución! Tu técnica fue perfecta. 🎯"
        elif es_valido:  # 80-89%
            return "Buen trabajo. Sigue practicando para perfeccionar. 👍"
        elif precision >= 60:
            return "Buen intento. Revisa la técnica y vuelve a intentar. 💪"
        else:
            return "Requiere más práctica. Concéntrate en la postura. 📚"
    
    def generar_sugerencias(self, metricas: dict, parametros_ideales: dict) -> list[str]:
        """Genera sugerencias específicas"""
        sugerencias = []
        
        angulo_real = metricas.get('angulo_rodilla_izq', 0)
        angulo_ideal = parametros_ideales.get('angulo_ideal', 90)
        
        if abs(angulo_real - angulo_ideal) > 10:
            sugerencias.append(f"Ajusta el ángulo de la rodilla (actual: {angulo_real}°, ideal: {angulo_ideal}°)")
        
        velocidad_real = metricas.get('velocidad', 0)
        velocidad_ideal = parametros_ideales.get('velocidad_ideal', 15)
        
        if velocidad_real < velocidad_ideal:
            sugerencias.append("Aumenta la velocidad de ejecución")
        
        return sugerencias

class NotificadorWebSocket(NotificadorTiempoReal):
    """
    Implementación con Socket.IO
    Solo implementa notificaciones
    """
    def __init__(self, socketio_client):
        self.socketio = socketio_client
    
    def enviar_retroalimentacion(self, usuario_id: int, mensaje: dict) -> None:
        """
        RN04: Retroalimentación en ≤2 segundos (pág. 35)
        US-006: WebSockets para feedback (pág. 15)
        """
        import time
        inicio = time.time()
        
        # Enviar via WebSocket
        self.socketio.emit('retroalimentacion', {
            'usuario_id': usuario_id,
            'mensaje': mensaje['texto'],
            'precision': mensaje['precision'],
            'valido': mensaje['valido'],
            'sugerencias': mensaje['sugerencias'],
            'timestamp': time.time()
        })
        
        latencia_ms = (time.time() - inicio) * 1000
        
        # Validar cumplimiento de RN04
        if latencia_ms > 2000:
            print(f"⚠️ ALERTA: Latencia {latencia_ms}ms excede límite de 2000ms")

class PostgreSQLRepositorio(RepositorioResultados):
    """
    Implementación con PostgreSQL
    Solo implementa persistencia
    """
    def __init__(self, db_connection):
        self.db = db_connection
    
    def guardar_ejecucion(self, ejecucion: dict) -> int:
        """
        Almacena en PostgreSQL (pág. 53)
        """
        query = """
            INSERT INTO ejecucion_gesto 
            (sesion_id, gesto_tecnico_id, timestamp_inicio, duracion_ms, estado)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING id
        """
        cursor = self.db.cursor()
        cursor.execute(query, (
            ejecucion['sesion_id'],
            ejecucion['gesto_tecnico_id'],
            ejecucion['timestamp_inicio'],
            ejecucion['duracion_ms'],
            ejecucion['estado']
        ))
        ejecucion_id = cursor.fetchone()[0]
        self.db.commit()
        return ejecucion_id
    
    def guardar_metricas(self, sesion_id: int, metricas: dict) -> None:
        """
        Almacena métricas en InfluxDB para series temporales (pág. 47)
        """
        # En realidad esto iría a InfluxDB, no PostgreSQL
        # Aquí simplificado
        pass

class GeneradorEstadisticasImpl(GeneradorEstadisticas):
    """
    Implementación de cálculo de estadísticas
    Solo implementa estadísticas
    """
    def __init__(self, db_connection):
        self.db = db_connection
    
    def calcular_progreso(self, futbolista_id: int) -> dict:
        """
        RF06: Seguimiento del progreso (pág. 6)
        RN06: Últimas 5 sesiones (pág. 35)
        """
        query = """
            SELECT 
                g.nombre AS gesto,
                AVG(rv.puntuacion_precision) AS precision_promedio,
                COUNT(*) AS total_ejecuciones
            FROM sesion_entrenamiento se
            JOIN ejecucion_gesto eg ON se.id = eg.sesion_id
            JOIN resultado_validacion rv ON eg.id = rv.ejecucion_id
            JOIN gesto_tecnico g ON eg.gesto_tecnico_id = g.id
            WHERE se.usuario_id = %s
            GROUP BY g.nombre
            ORDER BY se.fecha_inicio DESC
            LIMIT 5
        """
        cursor = self.db.cursor()
        cursor.execute(query, (futbolista_id,))
        
        resultados = cursor.fetchall()
        
        return {
            "futbolista_id": futbolista_id,
            "progreso_por_gesto": [
                {
                    "gesto": row[0],
                    "precision_promedio": row[1],
                    "total_ejecuciones": row[2]
                }
                for row in resultados
            ]
        }

# ===================================
# CASO DE USO - Usa solo las interfaces necesarias
# ===================================

class ValidarGestoUseCase:
    """
    Caso de uso que usa interfaces segregadas
    Solo depende de lo que necesita (ISP)
    """
    def __init__(
        self,
        extractor: ExtractorKeypoints,           # Solo extracción
        calculador: CalculadorMetricas,          # Solo cálculos
        validador: ValidadorPrecision,           # Solo validación
        generador_feedback: GeneradorRetroalimentacion,  # Solo feedback
        notificador: NotificadorTiempoReal,      # Solo notificaciones
        repositorio: RepositorioResultados       # Solo persistencia
    ):
        """
        Inyección de dependencias con interfaces específicas
        Implementa DIP + ISP
        """
        self._extractor = extractor
        self._calculador = calculador
        self._validador = validador
        self._generador = generador_feedback
        self._notificador = notificador
        self._repositorio = repositorio
    
    def ejecutar(self, video_stream: bytes, gesto_tipo: str, usuario_id: int) -> dict:
        """
        US-005: Sistema debe validar gestos técnicos con ≥80% precisión (pág. 15)
        """
        import time
        inicio = time.time()
        
        # 1. Extraer keypoints
        keypoints = self._extractor.extraer_keypoints(video_stream)
        
        # 2. Calcular métricas
        metricas = {
            'angulos': self._calculador.calcular_angulos(keypoints),
            'velocidad': self._calculador.calcular_velocidad(keypoints, []),
            'fuerza': self._calculador.calcular_fuerza(keypoints)
        }
        
        # 3. Validar precisión
        precision = self._validador.validar_gesto(metricas, gesto_tipo)
        es_valido = precision >= 80.0  # RN01
        
        # 4. Generar retroalimentación
        mensaje = self._generador.generar_mensaje(precision, es_valido)
        sugerencias = self._generador.generar_sugerencias(metricas, {
            'angulo_ideal': 90.0,
            'velocidad_ideal': 15.0
        })
        
        # 5. Persistir resultado
        ejecucion_id = self._repositorio.guardar_ejecucion({
            'sesion_id': 1,  # Simplificado
            'gesto_tecnico_id': 1,
            'timestamp_inicio': time.time(),
            'duracion_ms': int((time.time() - inicio) * 1000),
            'estado': 'valido' if es_valido else 'invalido'
        })
        
        # 6. Notificar en tiempo real (RN04: ≤2 segundos)
        tiempo_procesamiento_ms = int((time.time() - inicio) * 1000)
        
        if tiempo_procesamiento_ms <= 2000:
            self._notificador.enviar_retroalimentacion(usuario_id, {
                'texto': mensaje,
                'precision': precision,
                'valido': es_valido,
                'sugerencias': sugerencias
            })
        
        return {
            'ejecucion_id': ejecucion_id,
            'precision': precision,
            'valido': es_valido,
            'mensaje': mensaje,
            'sugerencias': sugerencias,
            'tiempo_procesamiento_ms': tiempo_procesamiento_ms
        }

# ===================================
# CONFIGURACIÓN - Inyección de dependencias
# ===================================

def configurar_sistema(db_connection, socketio_client):
    """
    Configuración según documento (pág. 22-33)
    """
    # Crear implementaciones concretas
    extractor = OpenCVExtractor()
    calculador = CalculadorMetricasImpl()
    validador = ValidadorPrecisionML()
    generador = GeneradorRetroalimentacionImpl()
    notificador = NotificadorWebSocket(socketio_client)
    repositorio = PostgreSQLRepositorio(db_connection)
    
    # Crear caso de uso con dependencias
    validar_gesto_usecase = ValidarGestoUseCase(
        extractor=extractor,
        calculador=calculador,
        validador=validador,
        generador_feedback=generador,
        notificador=notificador,
        repositorio=repositorio
    )
    
    return validar_gesto_usecase

# ===================================
# EJEMPLO: Cliente que solo necesita estadísticas
# ===================================

class ConsultarProgresoUseCase:
    """
    Caso de uso que SOLO necesita estadísticas
    No depende de extracción, validación, ni notificaciones
    ✅ CUMPLE ISP
    """
    def __init__(self, generador_estadisticas: GeneradorEstadisticas):
        self._generador = generador_estadisticas
    
    def ejecutar(self, futbolista_id: int) -> dict:
        """
        RF06: Sistema debe mostrar progreso del futbolista (pág. 6)
        """
        return self._generador.calcular_progreso(futbolista_id)