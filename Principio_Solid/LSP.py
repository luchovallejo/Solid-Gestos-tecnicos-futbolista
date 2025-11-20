# ===================================
# JERARQUÍA CORRECTA - Basada en comportamientos comunes
# ===================================

from abc import abstractmethod


class Usuario(ABC):
    """
    Clase base abstracta según documento (pág. 72)
    Solo contiene comportamientos COMUNES a todos los usuarios
    """
    def __init__(self, id: int, nombre: str, email: str, rol: str):
        self.id = id
        self.nombre = nombre
        self.email = email
        self.rol = rol
        self.activo = True
    
    def autenticarse(self, password: str) -> bool:
        """Comportamiento COMÚN - Todos los usuarios se autentican"""
        # Lógica de autenticación OAuth 2.0 (documento pág. 43)
        return True
    
    def actualizar_perfil(self, datos: dict) -> None:
        """Comportamiento COMÚN - Todos pueden actualizar perfil"""
        self.nombre = datos.get('nombre', self.nombre)
    
    def desactivar_cuenta(self) -> None:
        """Comportamiento COMÚN - Todas las cuentas pueden desactivarse"""
        self.activo = False

# ===================================
# INTERFACES ESPECÍFICAS - Segregar comportamientos
# ===================================

class Entrenable(ABC):
    """
    Interface para entidades que pueden entrenar
    Solo Futbolista implementa esto
    """
    @abstractmethod
    def iniciar_sesion_entrenamiento(self, gesto_id: int) -> int:
        """Retorna ID de sesión creada"""
        pass
    
    @abstractmethod
    def obtener_progreso(self) -> dict:
        """RF06: Seguimiento del progreso (pág. 6)"""
        pass

class AsignadorEjercicios(ABC):
    """
    Interface para entidades que pueden asignar ejercicios
    Solo Entrenador implementa esto
    """
    @abstractmethod
    def asignar_ejercicio(self, futbolista_id: int, plan: dict) -> None:
        """RN03: Entrenador solo asigna a su grupo (pág. 34)"""
        pass
    
    @abstractmethod
    def obtener_futbolistas_autorizados(self) -> list:
        """Retorna lista de futbolistas bajo supervisión"""
        pass

class GestorSistema(ABC):
    """
    Interface para entidades que gestionan el sistema
    Solo Administrador implementa esto
    """
    @abstractmethod
    def gestionar_suscripciones(self, usuario_id: int, plan: str) -> None:
        """US-003: Gestionar suscripciones y roles (pág. 14)"""
        pass
    
    @abstractmethod
    def generar_auditoria(self) -> dict:
        """Generar reportes de auditoría"""
        pass

# ===================================
# IMPLEMENTACIONES CONCRETAS - Cumplen LSP
# ===================================

class Futbolista(Usuario, Entrenable):
    """
    Implementa US-001: Como futbolista, quiero registrarme (pág. 14)
    Hereda de Usuario e implementa Entrenable
    """
    def __init__(self, id: int, nombre: str, email: str):
        super().__init__(id, nombre, email, rol="futbolista")
        self.nivel_habilidad = "principiante"
        self.efectividad_basica = 0.0
        self.acceso_contenido_avanzado = False
        self.sesiones_realizadas = []
    
    # Implementación de Entrenable
    def iniciar_sesion_entrenamiento(self, gesto_id: int) -> int:
        """
        RF: Sistema debe permitir practicar gestos técnicos (pág. 5-7)
        RN05: No más de 3 sesiones consecutivas (pág. 35)
        """
        # Validar regla de negocio RN05
        if self._tiene_tres_sesiones_consecutivas(gesto_id):
            raise ValueError("Requiere descanso de 10 minutos")
        
        sesion_id = self._crear_sesion(gesto_id)
        self.sesiones_realizadas.append(sesion_id)
        return sesion_id
    
    def obtener_progreso(self) -> dict:
        """
        RF06: Sistema debe registrar y mostrar progreso (pág. 6)
        RN06: Almacenar mínimo últimas 5 sesiones (pág. 35)
        """
        ultimas_sesiones = self.sesiones_realizadas[-5:]
        return {
            "futbolista_id": self.id,
            "nivel_habilidad": self.nivel_habilidad,
            "efectividad_basica": self.efectividad_basica,
            "ultimas_sesiones": ultimas_sesiones
        }
    
    def puede_acceder_contenido_avanzado(self) -> bool:
        """
        RN02: Acceso a contenido avanzado con 70% efectividad (pág. 34)
        """
        return self.efectividad_basica >= 70.0
    
    def _tiene_tres_sesiones_consecutivas(self, gesto_id: int) -> bool:
        """Implementa RN05"""
        # Lógica de validación
        return False
    
    def _crear_sesion(self, gesto_id: int) -> int:
        """Crea sesión en BD"""
        return 123  # ID de ejemplo

class Entrenador(Usuario, AsignadorEjercicios):
    """
    Implementa US-002: Como entrenador, quiero gestionar futbolistas (pág. 14)
    Hereda de Usuario e implementa AsignadorEjercicios
    """
    def __init__(self, id: int, nombre: str, email: str):
        super().__init__(id, nombre, email, rol="entrenador")
        self.certificacion = None
        self.años_experiencia = 0
        self.futbolistas_autorizados = []
    
    # Implementación de AsignadorEjercicios
    def asignar_ejercicio(self, futbolista_id: int, plan: dict) -> None:
        """
        RN03: Entrenador solo puede asignar a su grupo autorizado (pág. 34)
        US-015: Asignar ejercicios personalizados (pág. 17)
        """
        # Validar regla de negocio RN03
        if futbolista_id not in self.futbolistas_autorizados:
            raise PermissionError("Futbolista no autorizado en tu grupo")
        
        # Crear plan de entrenamiento
        self._crear_plan_entrenamiento(futbolista_id, plan)
    
    def obtener_futbolistas_autorizados(self) -> list:
        """
        US-002: Gestionar lista de futbolistas autorizados (pág. 14)
        """
        return self.futbolistas_autorizados
    
    def agregar_futbolista(self, futbolista_id: int) -> None:
        """Autorizar futbolista en el grupo"""
        if futbolista_id not in self.futbolistas_autorizados:
            self.futbolistas_autorizados.append(futbolista_id)
    
    def generar_reporte_rendimiento(self, futbolista_id: int) -> dict:
        """
        US-012: Generar reportes de rendimiento (pág. 17)
        """
        if futbolista_id not in self.futbolistas_autorizados:
            raise PermissionError("No tienes acceso a este futbolista")
        
        return {
            "futbolista_id": futbolista_id,
            "reporte": "Análisis comparativo de rendimiento"
        }
    
    def _crear_plan_entrenamiento(self, futbolista_id: int, plan: dict):
        """Persistir plan en BD"""
        pass

class Administrador(Usuario, GestorSistema):
    """
    Implementa US-003: Como administrador, quiero gestionar suscripciones (pág. 14)
    Hereda de Usuario e implementa GestorSistema
    """
    def __init__(self, id: int, nombre: str, email: str):
        super().__init__(id, nombre, email, rol="administrador")
        self.nivel_acceso = "super"
    
    # Implementación de GestorSistema
    def gestionar_suscripciones(self, usuario_id: int, plan: str) -> None:
        """
        US-003: Panel de administración, modelo freemium (pág. 14)
        RN14: Modelo freemium (pág. 37)
        """
        # Actualizar plan de suscripción
        self._actualizar_plan(usuario_id, plan)
        
        # Registrar en auditoría
        self._registrar_auditoria(
            accion="CAMBIO_SUSCRIPCION",
            usuario_afectado=usuario_id,
            nuevo_plan=plan
        )
    
    def generar_auditoria(self) -> dict:
        """
        Generar reporte completo de auditoría del sistema
        """
        return {
            "fecha": "2025-01-15",
            "eventos": [],
            "usuarios_activos": 0
        }
    
    def modificar_rol_usuario(self, usuario_id: int, nuevo_rol: str) -> None:
        """
        US-003: Gestionar roles de usuarios (pág. 14)
        """
        self._actualizar_rol(usuario_id, nuevo_rol)
        self._registrar_auditoria(
            accion="CAMBIO_ROL",
            usuario_afectado=usuario_id,
            nuevo_rol=nuevo_rol
        )
    
    def _actualizar_plan(self, usuario_id: int, plan: str):
        """Actualizar en BD"""
        pass
    
    def _actualizar_rol(self, usuario_id: int, rol: str):
        """Actualizar en BD"""
        pass
    
    def _registrar_auditoria(self, **kwargs):
        """Registrar en tabla AUDITORIA (pág. 91)"""
        pass

# ===================================
# USO - Cumple LSP perfectamente
# ===================================

def autenticar_usuario(usuario: Usuario, password: str) -> bool:
    """
    Función que acepta cualquier Usuario
    CUMPLE LSP: Funciona con Futbolista, Entrenador y Administrador
    """
    return usuario.autenticarse(password)

def actualizar_datos_usuario(usuario: Usuario, datos: dict) -> None:
    """
    Función que acepta cualquier Usuario
    CUMPLE LSP: Funciona con todas las subclases sin excepciones
    """
    usuario.actualizar_perfil(datos)

def procesar_sesion_entrenamiento(entrenable: Entrenable, gesto_id: int):
    """
    Función específica para entidades que pueden entrenar
    Solo acepta objetos que implementan Entrenable
    """
    sesion_id = entrenable.iniciar_sesion_entrenamiento(gesto_id)
    progreso = entrenable.obtener_progreso()
    return {"sesion_id": sesion_id, "progreso": progreso}

def gestionar_plan_entrenamiento(asignador: AsignadorEjercicios, futbolista_id: int, plan: dict):
    """
    Función específica para entidades que asignan ejercicios
    Solo acepta objetos que implementan AsignadorEjercicios
    """
    futbolistas = asignador.obtener_futbolistas_autorizados()
    if futbolista_id in futbolistas:
        asignador.asignar_ejercicio(futbolista_id, plan)

# ===================================
# EJEMPLO DE USO
# ===================================

# Crear instancias
futbolista = Futbolista(1, "Juan Pérez", "juan@mail.com")
entrenador = Entrenador(2, "Carlos López", "carlos@mail.com")
admin = Administrador(3, "Ana Gómez", "ana@mail.com")

# ✅ LSP: Todas las subclases pueden usar funciones de Usuario
autenticar_usuario(futbolista, "pass123")  # ✅ OK
autenticar_usuario(entrenador, "pass456")  # ✅ OK
autenticar_usuario(admin, "pass789")       # ✅ OK

actualizar_datos_usuario(futbolista, {"nombre": "Juan Carlos"})  # ✅ OK
actualizar_datos_usuario(entrenador, {"nombre": "Carlos J."})    # ✅ OK
actualizar_datos_usuario(admin, {"nombre": "Ana María"})         # ✅ OK

# ✅ Funciones específicas solo aceptan interfaces correctas
procesar_sesion_entrenamiento(futbolista, gesto_id=1)  # ✅ OK
# procesar_sesion_entrenamiento(entrenador, gesto_id=1)  # ❌ Error de tipo (correcto)

entrenador.agregar_futbolista(futbolista.id)
gestionar_plan_entrenamiento(entrenador, futbolista.id, {"ejercicio": "pases"})  # ✅ OK
# gestionar_plan_entrenamiento(futbolista, 2, {"ejercicio": "pases"})  # ❌ Error de tipo (correcto)