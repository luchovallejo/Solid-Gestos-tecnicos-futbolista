# domain/services/reglas_negocio_service.py
"""
Servicio de Dominio - Reglas de negocio complejas
Según documento (pág. 34-37)
"""
from domain.entities.futbolista import Futbolista
from domain.entities.gesto_tecnico import GestoTecnico
from domain.value_objects.precision import Precision

class ReglasNegocioService:
    """
    Servicio de dominio que encapsula reglas de negocio complejas
    """
    
    @staticmethod
    def validar_acceso_contenido_avanzado(futbolista: Futbolista) -> bool:
        """
        RN02: Acceso a contenido avanzado requiere 70% efectividad (pág. 34)
        """
        return futbolista.efectividad_basica >= 70.0
    
    @staticmethod
    def validar_puede_iniciar_sesion(
        futbolista: Futbolista,
        gesto: GestoTecnico
    ) -> tuple[bool, str]:
        """
        Valida si un futbolista puede iniciar una sesión
        Aplica múltiples reglas de negocio
        """
        # RN05: No más de 3 sesiones consecutivas sin descanso
        if not futbolista.puede_iniciar_sesion(gesto.id):
            return False, "Requiere descanso de 10 minutos (RN05)"
        
        # RN02: Verificar acceso a contenido según nivel
        if not futbolista.puede_acceder_gesto(gesto):
            return False, f"Requiere {gesto.dificultad} de efectividad (RN02)"
        
        # RN14: Verificar si requiere suscripción
        if gesto.requiere_suscripcion:
            # Aquí se validaría con la entidad Suscripcion
            return True, "OK"
        
        return True, "OK"
    
    @staticmethod
    def calcular_efectividad_global(
        sesiones: list
    ) -> float:
        """
        Calcula efectividad global basada en últimas sesiones
        RN06: Basado en últimas 5 sesiones (pág. 35)
        """
        if not sesiones:
            return 0.0
        
        # Tomar últimas 5 sesiones
        sesiones_recientes = sesiones[-5:]
        
        total_precision = sum(s.promedio_precision for s in sesiones_recientes)
        return total_precision / len(sesiones_recientes)