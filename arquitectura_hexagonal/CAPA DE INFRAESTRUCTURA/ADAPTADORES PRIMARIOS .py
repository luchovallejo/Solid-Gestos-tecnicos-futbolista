# infrastructure/adapters/input/rest/gesto_controller.py
"""
Adaptador REST API
Punto de entrada HTTP según documento (pág. 51-53)
"""
from flask import Blueprint, request, jsonify
from application.use_cases.validar_gesto_use_case import ValidarGestoUseCase
from application.dtos.validar_gesto_dto import ValidarGestoInputDTO
from infrastructure.config.dependency_container import DependencyContainer

gesto_bp = Blueprint('gestos', __name__, url_prefix='/api/gestos')

class GestoController:
    """
    Controlador REST para endpoints de gestos
    Adaptador primario de la arquitectura hexagonal
    """
    def __init__(self, container: DependencyContainer):
        self._container = container
    
    def validar_gesto(self):
        """
        POST /api/gestos/validar
        US-005: Validar gestos técnicos (pág. 15)
        """
        try:
            # 1. Extraer datos del request HTTP
            datos = request.json
            
            # 2. Validar entrada básica
            self._validar_request(datos)
            
            # 3. Crear DTO de entrada
            input_dto = ValidarGestoInputDTO(
                futbolista_id=datos['futbolista_id'],
                gesto_tecnico_id=datos['gesto_tecnico_id'],
                keypoints=datos['keypoints'],
                timestamp=datos.get('timestamp', '')
            )
            
            # 4. Obtener caso de uso del contenedor
            usecase = self._container.get_validar_gesto_usecase()
            
            # 5. Ejecutar caso de uso
            output_dto = usecase.ejecutar(input_dto)
            
            # 6. Construir respuesta HTTP
            return jsonify({
                "success": True,
                "data": {
                    "ejecucion_id": output_dto.ejecucion_id,
                    "valido": output_dto.valido,
                    "precision": output_dto.precision,
                    "mensaje": output_dto.mensaje,
                    "tiempo_procesamiento_ms": output_dto.tiempo_procesamiento_ms,
                    "sugerencias": output_dto.sugerencias
                }
            }), 200
            
        except ValueError as e:
            return jsonify({"success": False, "error": str(e)}), 400
        except PermissionError as e:
            return jsonify({"success": False, "error": str(e)}), 403
        except Exception as e:
            return jsonify({"success": False, "error": "Error interno del servidor"}), 500
    
    def _validar_request(self, datos: dict) -> None:
        """Validación básica de entrada HTTP"""
        required_fields = ['futbolista_id', 'gesto_tecnico_id', 'keypoints']
        for field in required_fields:
            if field not in datos:
                raise ValueError(f"Campo requerido: {field}")

# Registrar rutas
@gesto_bp.route('/validar', methods=['POST'])
def validar():
    container = request.app.config['DEPENDENCY_CONTAINER']
    controller = GestoController(container)
    return controller.validar_gesto()

# infrastructure/adapters/input/websocket/retroalimentacion_handler.py
"""
Adaptador WebSocket
Comunicación en tiempo real según documento (pág. 41, 51)
"""
from socketio import AsyncServer
from application.use_cases.validar_gesto_use_case import ValidarGestoUseCase

class RetroalimentacionHandler:
    """
    Manejador de eventos WebSocket
    RN04: Retroalimentación ≤2 segundos (pág. 35)
    """
    def __init__(self, sio: AsyncServer, container):
        self.sio = sio
        self.container = container
        self._registrar_eventos()
    
    def _registrar_eventos(self):
        """Registra listeners de eventos WebSocket"""
        
        @self.sio.on('conectar_usuario')
        async def on_conectar(sid, data):
            """Usuario se conecta y se une a su sala"""
            usuario_id = data.get('usuario_id')
            await self.sio.enter_room(sid, f'user_{usuario_id}')
            await self.sio.emit('conectado', {
                'mensaje': 'Conectado al sistema de retroalimentación'
            }, room=sid)
        
        @self.sio.on('iniciar_captura')
        async def on_iniciar_captura(sid, data):
            """Inicia captura de gesto en tiempo real"""
            # Lógica de streaming en tiempo real
            pass