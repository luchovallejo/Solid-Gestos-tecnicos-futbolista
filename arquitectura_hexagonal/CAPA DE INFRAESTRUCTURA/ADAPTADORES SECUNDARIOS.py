# infrastructure/adapters/output/repositories/postgresql_futbolista_repository.py
"""
Adaptador PostgreSQL para FutbolistaRepository
Implementación concreta según documento (pág. 53)
"""
import psycopg2
from typing import Optional, List
from domain.entities.futbolista import Futbolista
from domain.repositories.futbolista_repository import FutbolistaRepository
from domain.value_objects.email import Email

class PostgreSQLFutbolistaRepository(FutbolistaRepository):
    """
    Implementación concreta del puerto FutbolistaRepository
    Usa PostgreSQL según documento (pág. 42)
    """
    def __init__(self, connection_string: str):
        self._conn = psycopg2.connect(connection_string)
    
    def guardar(self, futbolista: Futbolista) -> None:
        """
        Persiste un futbolista en PostgreSQL
        US-001: Sistema de registro (pág. 14)
        """
        cursor = self._conn.cursor()
        
        query = """
            INSERT INTO futbolista (
                id, nombre, email, nivel_habilidad,
                efectividad_gestos_basicos, acceso_contenido_avanzado
            )
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (id) DO UPDATE SET
                nombre = EXCLUDED.nombre,
                nivel_habilidad = EXCLUDED.nivel_habilidad,
                efectividad_gestos_basicos = EXCLUDED.efectividad_gestos_basicos,
                acceso_contenido_avanzado = EXCLUDED.acceso_contenido_avanzado
        """
        
        cursor.execute(query, (
            futbolista.id,
            futbolista.nombre,
            futbolista.email,
            futbolista.nivel_habilidad,
            futbolista.efectividad_basica,
            futbolista.acceso_contenido_avanzado
        ))
        
        self._conn.commit()
    
    def obtener_por_id(self, id: int) -> Optional[Futbolista]:
        """Recupera futbolista por ID"""
        cursor = self._conn.cursor()
        
        query = """
            SELECT id, nombre, email, nivel_habilidad, efectividad_gestos_basicos
            FROM futbolista
            WHERE id = %s
        """
        
        cursor.execute(query, (id,))
        row = cursor.fetchone()
        
        if not row:
            return None
        
        return Futbolista(
            id=row[0],
            nombre=row[1],
            email=row[2],
            nivel_habilidad=row[3],
            efectividad_basica=row[4]
        )
    
    def obtener_por_email(self, email: str) -> Optional[Futbolista]:
        """
        Recupera futbolista por email
        Usado en autenticación
        """
        cursor = self._conn.cursor()
        
        query = """
            SELECT id, nombre, email, nivel_habilidad, efectividad_gestos_basicos
            FROM futbolista
            WHERE email = %s
        """
        
        cursor.execute(query, (email,))
        row = cursor.fetchone()
        
        if not row:
            return None
        
        return Futbolista(
            id=row[0],
            nombre=row[1],
            email=row[2],
            nivel_habilidad=row[3],
            efectividad_basica=row[4]
        )
    
    def actualizar(self, futbolista: Futbolista) -> None:
        """Actualiza datos de futbolista"""
        self.guardar(futbolista)  # Usa UPSERT
    
    def obtener_por_entrenador(self, entrenador_id: int) -> List[Futbolista]:
        """
        RN03: Obtiene futbolistas autorizados (pág. 34)
        """
        cursor = self._conn.cursor()
        
        query = """
            SELECT f.id, f.nombre, f.email, f.nivel_habilidad, f.efectividad_gestos_basicos
            FROM futbolista f
            JOIN futbolista_grupo fg ON f.id = fg.futbolista_id
            JOIN grupo_entrenamiento g ON fg.grupo_id = g.id
            WHERE g.entrenador_id = %s AND g.activo = TRUE
        """
        
        cursor.execute(query, (entrenador_id,))
        rows = cursor.fetchall()
        
        return [
            Futbolista(
                id=row[0],
                nombre=row[1],
                email=row[2],
                nivel_habilidad=row[3],
                efectividad_basica=row[4]
            )
            for row in rows
        ]

#