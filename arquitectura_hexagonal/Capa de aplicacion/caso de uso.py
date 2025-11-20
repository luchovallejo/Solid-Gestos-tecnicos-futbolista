# application/use_cases/validar_gesto_use_case.py
"""
Caso de Uso: Validar Gesto Técnico
US-004, US-005, US-006: Captura, validación y retroalimentación (pág. 15)
"""
from domain.entities.futbolista import Futbolista
from domain.entities.gesto_tecnico import GestoTecnico
from domain.entities.ejecucion_gesto import EjecucionGesto
from domain.entities.resultado_validacion import ResultadoValidacion
from domain.entities.sesion_entrenamiento import SesionEntrenamiento
from domain.repositories.futbolista_repository import FutbolistaRepository
from domain.repositories.gesto_repository import GestoRepository
from domain.repositories.sesion_repository import SesionRepository
from domain.services.validador_gesto_service import ValidadorGestoService
from domain.value_objects.precision import Precision
from application.dtos.validar_gesto_dto import ValidarGestoInputDTO, ValidarGestoOutputDTO
from application.ports.notificador_port import NotificadorPort
import time
from datetime import datetime

class ValidarGestoUseCase:
    """
    Caso de uso que coordina la validación de un gesto técnico
    Implementa US-005: Validar gestos con ≥80% precisión (pág. 15)
    """
    def __init__(
        self,
        futbolista_repo: FutbolistaRepository,
        gesto_repo: GestoRepository,
        sesion_repo: SesionRepository,
        validador_service: ValidadorGestoService,
        notificador: NotificadorPort
    ):
        """
        Inyección de dependencias - Solo interfaces (DIP)
        """
        self._futbolista_repo = futbolista_repo
        self._gesto_repo = gesto_repo
        self._sesion_repo = sesion_repo
        self._validador = validador_service
        self._notificador = notificador
    
    def ejecutar(self, input_dto: ValidarGestoInputDTO) -> ValidarGestoOutputDTO:
        """
        Ejecuta el caso de uso completo
        RN01: Validación ≥80%
        RN04: Retroalimentación ≤2 segundos
        """
        inicio = time.time()
        
        # 1. Obtener entidades del dominio
        futbolista = self._futbolista_repo.obtener_por_id(input_dto.futbolista_id)
        if not futbolista:
            raise ValueError(f"Futbolista {input_dto.futbolista_id} no encontrado")
        
        gesto = self._gesto_repo.obtener_por_id(input_dto.gesto_tecnico_id)
        if not gesto:
            raise ValueError(f"Gesto {input_dto.gesto_tecnico_id} no encontrado")
        
        # 2. Validar reglas de negocio de dominio
        puede_iniciar, mensaje = ReglasNegocioService.validar_puede_iniciar_sesion(
            futbolista, gesto
        )
        
        if not puede_iniciar:
            return ValidarGestoOutputDTO(
                ejecucion_id=None,
                valido=False,
                precision=0.0,
                mensaje=mensaje,
                tiempo_procesamiento_ms=int((time.time() - inicio) * 1000),
                sugerencias=[]
            )
        
        # 3. Obtener o crear sesión activa
        sesion = self._obtener_sesion_activa(futbolista.id, gesto.id)
        
        # 4. Crear entidad EjecucionGesto
        ejecucion = EjecucionGesto(
            id=None,  # Se asignará al persistir
            sesion_id=sesion.id,
            gesto_tecnico=gesto,
            keypoints=input_dto.keypoints,
            timestamp_inicio=datetime.now()
        )
        
        # 5. Validar con servicio externo (OpenCV/MediaPipe)
        precision = self._validador.calcular_precision(
            input_dto.keypoints,
            gesto.nombre
        )
        
        metricas = self._validador.calcular_metricas(input_dto.keypoints)
        
        # 6. Crear resultado de validación
        tiempo_ms = int((time.time() - inicio) * 1000)
        
        resultado = ResultadoValidacion(
            id=None,
            ejecucion_id=ejecucion.id,
            precision=precision,
            puntuacion_potencia=metricas.get('potencia', 0),
            puntuacion_tecnica=metricas.get('tecnica', 0),
            tiempo_procesamiento_ms=tiempo_ms
        )
        
        # Agregar áreas de mejora
        if not resultado.es_valido:
            resultado.agregar_area_mejora(self._generar_sugerencia(metricas, gesto))
        
        # 7. Establecer resultado en la ejecución
        ejecucion.establecer_resultado(resultado)
        
        # 8. Agregar ejecución a la sesión
        sesion.agregar_ejecucion(ejecucion)
        
        # 9. Actualizar estadísticas del futbolista
        self._actualizar_estadisticas_futbolista(futbolista, sesion)
        
        # 10. Persistir cambios
        self._sesion_repo.guardar(sesion)
        self._futbolista_repo.actualizar(futbolista)
        
        # 11. Notificar en tiempo real (RN04: ≤2 segundos)
        if resultado.cumple_tiempo_limite():
            self._notificador.enviar_retroalimentacion(
                futbolista.id,
                self._crear_mensaje_retroalimentacion(resultado)
            )
        
        # 12. Retornar DTO de salida
        return ValidarGestoOutputDTO(
            ejecucion_id=ejecucion.id,
            valido=resultado.es_valido,
            precision=precision.valor,
            mensaje=self._generar_mensaje(resultado),
            tiempo_procesamiento_ms=tiempo_ms,
            sugerencias=resultado.areas_mejora
        )
    
    def _obtener_sesion_activa(
        self,
        futbolista_id: int,
        gesto_id: int
    ) -> SesionEntrenamiento:
        """Obtiene sesión activa o crea una nueva"""
        # Implementación simplificada
        return SesionEntrenamiento(
            id=1,  # Simplificado
            futbolista_id=futbolista_id,
            gesto_tecnico_id=gesto_id,
            fecha_inicio=datetime.now()
        )
    
    def _actualizar_estadisticas_futbolista(
        self,
        futbolista: Futbolista,
        sesion: SesionEntrenamiento
    ) -> None:
        """
        Actualiza efectividad del futbolista
        RN02: Controlar acceso a contenido avanzado (pág. 34)
        """
        nueva_efectividad = sesion.promedio_precision
        futbolista.actualizar_efectividad(nueva_efectividad)
    
    def _generar_mensaje(self, resultado: ResultadoValidacion) -> str:
        """
        RF05: Retroalimentación visual y auditiva (pág. 6)
        """
        if resultado.precision.valor >= 90:
            return "¡Excelente ejecución! Tu técnica fue perfecta. 🎯"
        elif resultado.es_valido:
            return "Buen trabajo. Sigue practicando para perfeccionar. 👍"
        elif resultado.precision.valor >= 60:
            return "Buen intento. Revisa la técnica y vuelve a intentar. 💪"
        else:
            return "Requiere más práctica. Concéntrate en la postura básica. 📚"
    
    def _generar_sugerencia(self, metricas: dict, gesto: GestoTecnico) -> str:
        """Genera sugerencias específicas basadas en métricas"""
        sugerencias = []
        
        if metricas.get('angulo', 0) < 80:
            sugerencias.append("Ajusta el ángulo de la rodilla")
        
        if metricas.get('velocidad', 0) < 10:
            sugerencias.append("Aumenta la velocidad de ejecución")
        
        return ", ".join(sugerencias) if sugerencias else "Repasa la técnica básica"
    
    def _crear_mensaje_retroalimentacion(
        self,
        resultado: ResultadoValidacion
    ) -> dict:
        """Crea estructura de mensaje para notificación WebSocket"""
        return {
            "precision": resultado.precision.valor,
            "valido": resultado.es_valido,
            "mensaje": self._generar_mensaje(resultado),
            "sugerencias": resultado.areas_mejora,
            "timestamp": resultado.timestamp_validacion.isoformat()
        }

# application/use_cases/crear_sesion_use_case.py
"""
Caso de Uso: Crear Sesión de Entrenamiento
Implementa inicio de sesión según RN05
"""
from domain.entities.futbolista import Futbolista
from domain.entities.gesto_tecnico import GestoTecnico
from domain.entities.sesion_entrenamiento import SesionEntrenamiento
from domain.repositories.futbolista_repository import FutbolistaRepository
from domain.repositories.gesto_repository import GestoRepository
from domain.repositories.sesion_repository import SesionRepository
from domain.services.reglas_negocio_service import ReglasNegocioService
from application.dtos.sesion_dto import CrearSesionInputDTO, CrearSesionOutputDTO
from datetime import datetime

class CrearSesionUseCase:
    """
    Caso de uso para crear una nueva sesión de entrenamiento
    """
    def __init__(
        self,
        futbolista_repo: FutbolistaRepository,
        gesto_repo: GestoRepository,
        sesion_repo: SesionRepository
    ):
        self._futbolista_repo = futbolista_repo
        self._gesto_repo = gesto_repo
        self._sesion_repo = sesion_repo
    
    def ejecutar(self, input_dto: CrearSesionInputDTO) -> CrearSesionOutputDTO:
        """
        Crea una nueva sesión validando reglas de negocio
        RN05: Límite de 3 sesiones consecutivas (pág. 35)
        """
        # 1. Obtener entidades
        futbolista = self._futbolista_repo.obtener_por_id(input_dto.futbolista_id)
        gesto = self._gesto_repo.obtener_por_id(input_dto.gesto_tecnico_id)
        
        # 2. Validar reglas de negocio
        puede_iniciar, mensaje = ReglasNegocioService.validar_puede_iniciar_sesion(
            futbolista, gesto
        )
        
        if not puede_iniciar:
            raise ValueError(mensaje)
        
        # 3. Crear sesión
        sesion = SesionEntrenamiento(
            id=None,
            futbolista_id=futbolista.id,
            gesto_tecnico_id=gesto.id,
            fecha_inicio=datetime.now()
        )
        
        # 4. Persistir
        sesion_id = self._sesion_repo.guardar(sesion)
        
        # 5. Registrar en futbolista
        futbolista.registrar_sesion_completada(gesto.id)
        self._futbolista_repo.actualizar(futbolista)
        
        return CrearSesionOutputDTO(
            sesion_id=sesion_id,
            mensaje="Sesión creada exitosamente",
            puede_continuar=True
        )

# application/use_cases/consultar_progreso_use_case.py
"""
Caso de Uso: Consultar Progreso
RF06: Seguimiento del progreso (pág. 6)
RN06: Últimas 5 sesiones (pág. 35)
"""
from domain.repositories.futbolista_repository import FutbolistaRepository
from domain.repositories.sesion_repository import SesionRepository
from domain.services.reglas_negocio_service import ReglasNegocioService
from application.dtos.progreso_dto import ConsultarProgresoInputDTO, ConsultarProgresoOutputDTO

class ConsultarProgresoUseCase:
    """
    Caso de uso para consultar el progreso de un futbolista
    """
    def __init__(
        self,
        futbolista_repo: FutbolistaRepository,
        sesion_repo: SesionRepository
    ):
        self._futbolista_repo = futbolista_repo
        self._sesion_repo = sesion_repo
    
    def ejecutar(self, input_dto: ConsultarProgresoInputDTO) -> ConsultarProgresoOutputDTO:
        """
        RF06: Sistema debe registrar y mostrar progreso (pág. 6)
        RN06: Almacenar mínimo últimas 5 sesiones (pág. 35)
        """
        # 1. Obtener futbolista
        futbolista = self._futbolista_repo.obtener_por_id(input_dto.futbolista_id)
        
        # 2. Obtener últimas 5 sesiones (RN06)
        sesiones = self._sesion_repo.obtener_ultimas_n_sesiones(
            futbolista.id,
            n=5
        )
        
        # 3. Calcular efectividad global
        efectividad = ReglasNegocioService.calcular_efectividad_global(sesiones)
        
        # 4. Preparar datos de progreso
        progreso_por_sesion = [
            {
                "sesion_id": s.id,
                "gesto": s.gesto_tecnico_id,
                "fecha": s.fecha_inicio.isoformat(),
                "precision_promedio": s.promedio_precision,
                "total_ejecuciones": len(s.ejecuciones)
            }
            for s in sesiones
        ]
        
        return ConsultarProgresoOutputDTO(
            futbolista_id=futbolista.id,
            nivel_habilidad=futbolista.nivel_habilidad,
            efectividad_basica=efectividad,
            acceso_contenido_avanzado=futbolista.acceso_contenido_avanzado,
            progreso_sesiones=progreso_por_sesion
        )

# application/use_cases/asignar_ejercicio_use_case.py
"""
Caso de Uso: Asignar Ejercicio Personalizado
US-015: Como entrenador, asignar ejercicios (pág. 17)
RN03: Entrenador solo asigna a su grupo (pág. 34)
"""
from domain.repositories.futbolista_repository import FutbolistaRepository
from application.dtos.ejercicio_dto import AsignarEjercicioInputDTO, AsignarEjercicioOutputDTO

class AsignarEjercicioUseCase:
    """
    Caso de uso para que un entrenador asigne ejercicios
    """
    def __init__(
        self,
        futbolista_repo: FutbolistaRepository
    ):
        self._futbolista_repo = futbolista_repo
    
    def ejecutar(self, input_dto: AsignarEjercicioInputDTO) -> AsignarEjercicioOutputDTO:
        """
        RN03: Entrenador solo puede asignar a su grupo autorizado (pág. 34)
        """
        # 1. Validar que futbolista pertenece al grupo del entrenador
        futbolistas_autorizados = self._futbolista_repo.obtener_por_entrenador(
            input_dto.entrenador_id
        )
        
        if input_dto.futbolista_id not in [f.id for f in futbolistas_autorizados]:
            raise PermissionError("Futbolista no autorizado en tu grupo (RN03)")
        
        # 2. Crear plan de entrenamiento
        # Implementación simplificada
        
        return AsignarEjercicioOutputDTO(
            plan_id=123,
            mensaje="Ejercicio asignado exitosamente"
        )