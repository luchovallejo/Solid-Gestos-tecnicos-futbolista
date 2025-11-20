# ===================================
# ENTIDAD DE DOMINIO - Solo datos y validaciones de negocio
# ===================================
class Usuario:
    """
    Responsabilidad ÚNICA: Representar un usuario con sus datos
    Según documento: "Gestión de identidad, autenticación, información básica"
    """
    def __init__(self, id: int, nombre: str, email: str, rol: str):
        self.id = id
        self.nombre = nombre
        self._email = None
        self.email = email  # Usa el setter con validación
        self.rol = rol
        self.activo = True
        self.fecha_registro = None
    
    @property
    def email(self) -> str:
        return self._email
    
    @email.setter
    def email(self, value: str):
        """Validación de negocio simple"""
        if '@' not in value:
            raise ValueError("Email inválido")
        self._email = value
    
    def desactivar(self):
        """Regla de negocio: cambio de estado"""
        self.activo = False

# ===================================
# SERVICIO DE AUTENTICACIÓN - Solo autenticación
# ===================================
class AutenticacionService:
    """
    Responsabilidad ÚNICA: Autenticar usuarios
    Implementa OAuth 2.0 / JWT según documento (pág. 43)
    """
    def __init__(self, password_hasher, token_generator):
        self._hasher = password_hasher
        self._token_generator = token_generator
    
    def autenticar(self, email: str, password: str) -> dict:
        """RF: US-001 - Sistema de registro y autenticación"""
        # 1. Verificar credenciales
        usuario = self._verificar_credenciales(email, password)
        
        # 2. Generar token JWT
        token = self._token_generator.generar(usuario)
        
        return {
            "usuario_id": usuario.id,
            "token": token,
            "rol": usuario.rol
        }
    
    def _verificar_credenciales(self, email: str, password: str):
        # Lógica de verificación
        pass

# ===================================
# REPOSITORIO - Solo persistencia
# ===================================
class UsuarioRepository:
    """
    Responsabilidad ÚNICA: Persistir y recuperar usuarios
    Según documento: PostgreSQL para datos estructurados (pág. 42)
    """
    def __init__(self, db_connection):
        self._db = db_connection
    
    def guardar(self, usuario: Usuario) -> None:
        """Implementa persistencia en PostgreSQL"""
        query = """
            INSERT INTO usuario (nombre, email, rol, activo, fecha_registro)
            VALUES (%s, %s, %s, %s, NOW())
        """
        self._db.execute(query, (
            usuario.nombre,
            usuario.email,
            usuario.rol,
            usuario.activo
        ))
    
    def obtener_por_email(self, email: str) -> Usuario:
        """Recupera usuario desde PostgreSQL"""
        query = "SELECT id, nombre, email, rol FROM usuario WHERE email = %s"
        row = self._db.fetch_one(query, (email,))
        
        return Usuario(
            id=row['id'],
            nombre=row['nombre'],
            email=row['email'],
            rol=row['rol']
        )

# ===================================
# SERVICIO DE NOTIFICACIONES - Solo envío de emails
# ===================================
class EmailService:
    """
    Responsabilidad ÚNICA: Enviar notificaciones por email
    Según documento: SendGrid/AWS SES (pág. 71)
    """
    def __init__(self, email_client):
        self._client = email_client
    
    def enviar_bienvenida(self, usuario: Usuario) -> None:
        """RF: US-001 - Confirmación por email"""
        mensaje = f"""
        Bienvenido {usuario.nombre} a CIPAS-System.
        Tu cuenta ha sido creada exitosamente.
        """
        self._client.enviar(
            destinatario=usuario.email,
            asunto="Bienvenido a CIPAS",
            cuerpo=mensaje
        )
    
    def enviar_recuperacion_password(self, usuario: Usuario, token: str):
        """Otra responsabilidad de notificaciones"""
        pass

# ===================================
# CASO DE USO - Orquestación
# ===================================
class RegistrarUsuarioUseCase:
    """
    Responsabilidad ÚNICA: Coordinar el registro de usuario
    Implementa US-001: Como futbolista, quiero registrarme (pág. 14)
    """
    def __init__(
        self,
        usuario_repo: UsuarioRepository,
        password_hasher,
        email_service: EmailService
    ):
        self._usuario_repo = usuario_repo
        self._hasher = password_hasher
        self._email_service = email_service
    
    def ejecutar(self, nombre: str, email: str, password: str, rol: str):
        """
        Criterios de aceptación US-001:
        - Validación de email
        - Contraseñas seguras
        - Confirmación por email
        """
        # 1. Crear entidad de dominio
        usuario = Usuario(id=None, nombre=nombre, email=email, rol=rol)
        
        # 2. Hash de contraseña (delegado)
        password_hash = self._hasher.hash(password)
        
        # 3. Persistir (delegado)
        self._usuario_repo.guardar(usuario)
        
        # 4. Notificar (delegado)
        self._email_service.enviar_bienvenida(usuario)
        
        return {"usuario_id": usuario.id, "mensaje": "Registro exitoso"}