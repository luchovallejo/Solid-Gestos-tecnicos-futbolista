# ===================================
# ABSTRACCIONES (PUERTOS) - Nivel alto
# ===================================

class RepositorioEjecuciones(ABC):
    """
    Puerto de salida según Arquitectura Hexagonal (pág. 73)
    Abstracción para persistencia
    """
    @abstractmethod
    def obtener_por_id(self, ejecucion_id: int) -> dict:
        pass
    
    @abstractmethod
    def guardar(self, ejecucion: dict) -> int:
        pass

class ServicioNotificacion(ABC):
    """
    Puerto de salida para notificaciones
    """
    @abstractmethod
    def enviar(self, usuario_id: int, mensaje: dict) -> None:
        pass

class ServicioProcesadorVideo(ABC):
    """
    Puerto de salida para procesamiento de video
    """
    @abstractmethod
    def procesar_frame(self, frame_data: bytes) -> dict:
        pass

# ===================================
# MÓDULO DE ALTO NIVEL - Depende de abstracciones
# ===================================

class ServicioRetroalimentacion:
    """
    Módulo de alto nivel según documento (pág. 74)
    ✅ CUMPLE DIP: Depende de abstracciones, no de implementaciones
    """
    def __init__(
        self,
        repositorio: RepositorioEjecuciones,      # Abstracción
        notificador: ServicioNotificacion,        # Abstracción
        procesador: ServicioProcesadorVideo       # Abstracción
    ):
        """
        Inyección de dependencias - DIP
        Las dependencias se inyectan desde afuera
        """
        self._repositorio = repositorio
        self._notificador = notificador
        self._procesador = procesador
    
    def generar_feedback(self, ejecucion_id: int, usuario_id: int) -> dict:
        """
        RN04: Retroalimentación en ≤2 segundos (pág. 35)
        US-006: Recibir retroalimentación visual/auditiva (pág. 15)
        """
        # 1. Obtener datos (delegado a abstracción)
        ejecucion = self._repositorio.obtener_por_id(ejecucion_id)
        
        # 2. Procesar video (delegado a abstracción)
        resultado = self._procesador.procesar_frame(ejecucion['frame_data'])
        
        # 3. Aplicar regla de negocio
        precision = resultado['precision']
        es_valido = precision >= 80.0  # RN01
        
        mensaje = {
            'precision': precision,
            'valido': es_valido,
            'mensaje': self._generar_texto(precision, es_valido)
        }
        
        # 4. Notificar (delegado a abstracción)
        self._notificador.enviar(usuario_id, mensaje)
        
        return mensaje
    
    def _generar_texto(self, precision: float, valido: bool) -> str:
        """Lógica de negocio pura"""
        if precision >= 90:
            return "¡Excelente ejecución!"
        elif valido:
            return "Buen trabajo"
        else:
            return "Requiere práctica"

# ===================================
# IMPLEMENTACIONES CONCRETAS (ADAPTADORES) - Nivel bajo
# ===================================

class PostgreSQLRepositorioEjecuciones(RepositorioEjecuciones):
    """
    Adaptador de salida - Implementación PostgreSQL
    Módulo de bajo nivel que implementa la abstracción
    """
    def __init__(self, connection_string: str):
        import psycopg2
        self._conn = psycopg2.connect(connection_string)
    
    def obtener_por_id(self, ejecucion_id: int) -> dict:
        """Implementación concreta con PostgreSQL"""
        cursor = self._conn.cursor()
        cursor.execute("""
            SELECT id, sesion_id, gesto_tecnico_id, keypoints_data, precision
            FROM ejecucion_gesto
            WHERE id = %s
        """, (ejecucion_id,))
        
        row = cursor.fetchone()
        return {
            'id': row[0],
            'sesion_id': row[1],
            'gesto_tecnico_id': row[2],
            'frame_data': row[3],
            'precision': row[4]
        }
    
    def guardar(self, ejecucion: dict) -> int:
        """Implementación concreta con PostgreSQL"""
        cursor = self._conn.cursor()
        cursor.execute("""
            INSERT INTO ejecucion_gesto (sesion_id, gesto_tecnico_id, keypoints_data)
            VALUES (%s, %s, %s)
            RETURNING id
        """, (ejecucion['sesion_id'], ejecucion['gesto_tecnico_id'], ejecucion['keypoints']))
        return cursor.fetchone()[0]

class MongoDBRepositorioEjecuciones(RepositorioEjecuciones):
    """
    ✅ Implementación alternativa con MongoDB
    Puedo cambiar de PostgreSQL a MongoDB sin modificar ServicioRetroalimentacion
    """
    def __init__(self, uri: str):
        from pymongo import MongoClient
        self._client = MongoClient(uri)
        self._db = self._client['cipas']
        self._collection = self._db['ejecuciones']
    
    def obtener_por_id(self, ejecucion_id: int) -> dict:
        """Implementación concreta con MongoDB"""
        doc = self._collection.find_one({"_id": ejecucion_id})
        return {
            'id': doc['_id'],
            'sesion_id': doc['sesion_id'],
            'gesto_tecnico_id': doc['gesto_tecnico_id'],
            'frame_data': doc['keypoints_data'],
            'precision': doc.get('precision', 0)
        }
    
    def guardar(self, ejecucion: dict) -> int:
        """Implementación concreta con MongoDB"""
        result = self._collection.insert_one({
            'sesion_id': ejecucion['sesion_id'],
            'gesto_tecnico_id': ejecucion['gesto_tecnico_id'],
            'keypoints_data': ejecucion['keypoints']
        })
        return result.inserted_id

class SocketIONotificador(ServicioNotificacion):
    """
    Adaptador de salida - Implementación Socket.IO
    Según documento (pág. 41, 51): WebSocket server
    """
    def __init__(self, socketio_instance):
        self._socketio = socketio_instance
    
    def enviar(self, usuario_id: int, mensaje: dict) -> None:
        """
        Implementación concreta con Socket.IO
        RN04: Retroalimentación en ≤2 segundos
        """
        self._socketio.emit('retroalimentacion', {
            'usuario_id': usuario_id,
            'precision': mensaje['precision'],
            'valido': mensaje['valido'],
            'mensaje': mensaje['mensaje'],
            'timestamp': time.time()
        }, room=f'user_{usuario_id}')

class gRPCNotificador(ServicioNotificacion):
    """
    ✅ Implementación alternativa con gRPC
    Puedo cambiar de Socket.IO a gRPC sin modificar ServicioRetroalimentacion
    """
    def __init__(self, grpc_channel):
        import grpc
        self._channel = grpc_channel
    
    def enviar(self, usuario_id: int, mensaje: dict) -> None:
        """Implementación concreta con gRPC"""
        # Código gRPC simplificado
        pass

class OpenCVProcesador(ServicioProcesadorVideo):
    """
    Adaptador de salida - Implementación OpenCV
    Según documento (pág. 41): OpenCV + MediaPipe
    """
    def __init__(self):
        import cv2
        import mediapipe as mp
        self._cv2 = cv2
        self._mp_pose = mp.solutions.pose
        self._pose = self._mp_pose.Pose()
    
    def procesar_frame(self, frame_data: bytes) -> dict:
        """
        Implementación concreta con OpenCV/MediaPipe
        US-004: Integración OpenCV/MediaPipe (pág. 15)
        """
        import numpy as np
        
        # Decodificar frame
        nparr = np.frombuffer(frame_data, np.uint8)
        frame = self._cv2.imdecode(nparr, self._cv2.IMREAD_COLOR)
        
        # Procesar con MediaPipe
        results = self._pose.process(self._cv2.cvtColor(frame, self._cv2.COLOR_BGR2RGB))
        
        # Calcular precisión
        precision = self._calcular_precision(results)
        
        return {
            'precision': precision,
            'keypoints': self._extraer_keypoints(results)
        }
    
    def _calcular_precision(self, results) -> float:
        # Algoritmo de cálculo
        return 85.5
    
    def _extraer_keypoints(self, results) -> list:
        # Extracción de keypoints
        return []

class TensorFlowProcesador(ServicioProcesadorVideo):
    """
    ✅ Implementación alternativa con TensorFlow
    Puedo cambiar de OpenCV a TensorFlow sin modificar ServicioRetroalimentacion
    """
    def __init__(self, modelo_path: str):
        import tensorflow as tf
        self._modelo = tf.keras.models.load_model(modelo_path)
    
    def procesar_frame(self, frame_data: bytes) -> dict:
        """Implementación concreta con TensorFlow"""
        # Procesamiento con modelo de deep learning
        return {
            'precision': 87.0,
            'keypoints': []
        }

# ===================================
# COMPOSICIÓN (DEPENDENCY INJECTION)
# ===================================

class DependencyContainer:
    """
    Contenedor de inversión de control
    Según documento (pág. 88): Configuración y inyección de dependencias
    """
    def __init__(self, config: dict):
        self._config = config
        self._servicios = {}
    
    def get_repositorio_ejecuciones(self) -> RepositorioEjecuciones:
        """Factory para crear repositorio según configuración"""
        if 'repositorio' not in self._servicios:
            db_type = self._config.get('database_type', 'postgresql')
            
            if db_type == 'postgresql':
                self._servicios['repositorio'] = PostgreSQLRepositorioEjecuciones(
                    self._config['postgresql_uri']
                )
            elif db_type == 'mongodb':
                # ✅ Cambiar a MongoDB sin modificar código de negocio
                self._servicios['repositorio'] = MongoDBRepositorioEjecuciones(
                    self._config['mongodb_uri']
                )
        
        return self._servicios['repositorio']
    
    def get_notificador(self) -> ServicioNotificacion:
        """Factory para crear notificador según configuración"""
        if 'notificador' not in self._servicios:
            notification_type = self._config.get('notification_type', 'socketio')
            
            if notification_type == 'socketio':
                self._servicios['notificador'] = SocketIONotificador(
                    self._config['socketio_instance']
                )
            elif notification_type == 'grpc':
                # ✅ Cambiar a gRPC sin modificar código de negocio
                self._servicios['notificador'] = gRPCNotificador(
                    self._config['grpc_channel']
                )
        
        return self._servicios['notificador']
    
    def get_procesador(self) -> ServicioProcesadorVideo:
        """Factory para crear procesador según configuración"""
        if 'procesador' not in self._servicios:
            processor_type = self._config.get('processor_type', 'opencv')
            
            if processor_type == 'opencv':
                self._servicios['procesador'] = OpenCVProcesador()
            elif processor_type == 'tensorflow':
                # ✅ Cambiar a TensorFlow sin modificar código de negocio
                self._servicios['procesador'] = TensorFlowProcesador(
                    self._config['modelo_tf_path']
                )
        
        return self._servicios['procesador']
    
    def get_servicio_retroalimentacion(self) -> ServicioRetroalimentacion:
        """
        Crear servicio de alto nivel con todas las dependencias inyectadas
        ✅ CUMPLE DIP perfectamente
        """
        return ServicioRetroalimentacion(
            repositorio=self.get_repositorio_ejecuciones(),
            notificador=self.get_notificador(),
            procesador=self.get_procesador()
        )

# ===================================
# USO - Configuración flexible
# ===================================

# Configuración para DESARROLLO (PostgreSQL + Socket.IO + OpenCV)
config_desarrollo = {
    'database_type': 'postgresql',
    'postgresql_uri': 'postgresql://localhost/cipas_dev',
    'notification_type': 'socketio',
    'socketio_instance': None,  # Simplificado
    'processor_type': 'opencv'
}

container_dev = DependencyContainer(config_desarrollo)
servicio_dev = container_dev.get_servicio_retroalimentacion()

# Configuración para PRODUCCIÓN (MongoDB + gRPC + TensorFlow)
config_produccion = {
    'database_type': 'mongodb',
    'mongodb_uri': 'mongodb://cluster.mongodb.net/cipas_prod',
    'notification_type': 'grpc',
    'grpc_channel': None,  # Simplificado
    'processor_type': 'tensorflow',
    'modelo_tf_path': 's3://cipas-models/precision_model.h5'
}

container_prod = DependencyContainer(config_produccion)
servicio_prod = container_prod.get_servicio_retroalimentacion()

# ✅ El MISMO código de ServicioRetroalimentacion funciona con ambas configuraciones
resultado_dev = servicio_dev.generar_feedback(ejecucion_id=1, usuario_id=123)
resultado_prod = servicio_prod.generar_feedback(ejecucion_id=1, usuario_id=123)

# ===================================
# TESTING - DIP hace el testing trivial
# ===================================

class MockRepositorio(RepositorioEjecuciones):
    """Mock para testing"""
    def obtener_por_id(self, ejecucion_id: int) -> dict:
        return {
            'id': ejecucion_id,
            'sesion_id': 1,
            'gesto_tecnico_id': 1,
            'frame_data': b'fake_frame',
            'precision': 85.0
        }
    
    def guardar(self, ejecucion: dict) -> int:
        return 999

class MockNotificador(ServicioNotificacion):
    """Mock para testing"""
    def __init__(self):
        self.mensajes_enviados = []
    
    def enviar(self, usuario_id: int, mensaje: dict) -> None:
        self.mensajes_enviados.append((usuario_id, mensaje))

class MockProcesador(ServicioProcesadorVideo):
    """Mock para testing"""
    def procesar_frame(self, frame_data: bytes) -> dict:
        return {'precision': 90.0, 'keypoints': []}

# Test unitario
def test_generar_feedback():
    # Arrange - Crear mocks
    repo_mock = MockRepositorio()
    notif_mock = MockNotificador()
    proc_mock = MockProcesador()
    
    # Crear servicio con mocks inyectados
    servicio = ServicioRetroalimentacion(
        repositorio=repo_mock,
        notificador=notif_mock,
        procesador=proc_mock
    )
    
    # Act
    resultado = servicio.generar_feedback(ejecucion_id=1, usuario_id=123)
    
    # Assert
    assert resultado['precision'] == 90.0
    assert resultado['valido'] is True
    assert len(notif_mock.mensajes_enviados) == 1
    assert notif_mock.mensajes_enviados[0][0] == 123