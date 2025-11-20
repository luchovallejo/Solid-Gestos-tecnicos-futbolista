# application/ports/notificador_port.py
"""
Puerto de salida para notificaciones
Usado por la capa de aplicación
"""
from abc import ABC, abstractmethod

class NotificadorPort(ABC):
    """
    Interface para notificaciones en tiempo real
    RN04: Retroalimentación ≤2 segundos (pág. 35)
    """
    @abstractmethod
    def enviar_retroalimentacion(self, usuario_id: int, mensaje: dict) -> None:
        """Envía retroalimentación en tiempo real via WebSocket"""
        pass
    
    @abstractmethod
    def enviar_alerta_descanso(self, usuario_id: int) -> None:
        """
        RN05: Alerta de descanso tras 3 sesiones (pág. 35)
        """
        pass