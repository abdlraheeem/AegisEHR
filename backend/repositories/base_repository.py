# Base Repository Pattern Implementation
# Follows SOLID principles with abstract base class

# SOLID Principles:
# Interface Segregation: Small, focused interface
# Dependency Inversion: High-level modules depend on abstractions
# Liskov Substitution: Derived classes can replace base class


from abc import ABC, abstractmethod
from typing import List, Optional, Any, Dict
from database.db_connection import get_db_connection



class IRepository(ABC):
    """
    Abstract base repository interface
    Defines contract for all repository implementations
    """
    
    @abstractmethod
    def get_by_id(self, entity_id: int) -> Optional[Dict]:
        """Retrieve entity by ID"""
        pass
    
    @abstractmethod
    def get_all(self) -> List[Dict]:
        """Retrieve all entities"""
        pass
    
    @abstractmethod
    def add(self, entity_data: Dict) -> int:
        """Add new entity, returns new ID"""
        pass
    
    @abstractmethod
    def update(self, entity_id: int, entity_data: Dict) -> bool:
        """Update existing entity"""
        pass
    
    @abstractmethod
    def delete(self, entity_id: int) -> bool:
        """Delete entity by ID"""
        pass


class BaseRepository(IRepository):
    """
    Base repository implementation with common database operations
    
    SOLID Principles Applied:
    - Single Responsibility: Only handles database CRUD operations
    - Open/Closed: Open for extension (inheritance), closed for modification
    """
    
    def __init__(self, table_name: str, primary_key: str):
        """
        Initialize repository with table information
        
        Args:
            table_name: Name of the database table
            primary_key: Name of the primary key column
        """
        self.table_name = table_name
        self.primary_key = primary_key
        self.connection = get_db_connection()
        
    def execute_query(self, query: str, params: tuple = None) -> List[Dict]:
        """
        Execute SELECT query and return results as dictionaries
        """
        cursor = self.connection.cursor()
        try:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
                
            if cursor.description:
                columns = [column[0] for column in cursor.description]
                results = []
                for row in cursor.fetchall():
                    results.append(dict(zip(columns, row)))
                return results
            return []
        finally:
            cursor.close()

    def execute_non_query(self, query: str, params: tuple = None) -> int:
        """
        Execute INSERT, UPDATE, DELETE queries
        """
        cursor = self.connection.cursor()
        try:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            self.connection.commit()
            return cursor.rowcount
        except Exception:
            self.connection.rollback()
            raise
        finally:
            cursor.close()
    
    def get_by_id(self, entity_id: int) -> Optional[Dict]:
        """
        Retrieve single entity by ID
        
        Args:
            entity_id: Primary key value
            
        Returns:
            Dictionary containing entity data or None
        """
        query = f"SELECT * FROM {self.table_name} WHERE {self.primary_key} = ?"
        results = self.execute_query(query, (entity_id,))
        return results[0] if results else None
    
    def get_all(self) -> List[Dict]:
        """
        Retrieve all entities from table
        
        Returns:
            List of dictionaries containing entity data
        """
        query = f"SELECT * FROM {self.table_name}"
        return self.execute_query(query)
    
    def add(self, entity_data: Dict) -> int:
        """
        Insert new entity into database
        
        Args:
            entity_data: Dictionary of column-value pairs
            
        Returns:
            ID of newly created entity
        """
        columns = ', '.join(entity_data.keys())
        placeholders = ', '.join(['?' for _ in entity_data])
        query = f"SET NOCOUNT ON; INSERT INTO {self.table_name} ({columns}) VALUES ({placeholders}); SELECT SCOPE_IDENTITY();"
        
        cursor = self.connection.cursor()
        try:
            cursor.execute(query, tuple(entity_data.values()))
            row = cursor.fetchone()
            new_id = row[0] if row else 0
            self.connection.commit()
            return int(new_id)
        except Exception:
            self.connection.rollback()
            raise
        finally:
            cursor.close()
    
    def update(self, entity_id: int, entity_data: Dict) -> bool:
        """
        Update existing entity
        
        Args:
            entity_id: Primary key value
            entity_data: Dictionary of column-value pairs to update
            
        Returns:
            True if update successful, False otherwise
        """
        set_clause = ', '.join([f"{key} = ?" for key in entity_data.keys()])
        query = f"UPDATE {self.table_name} SET {set_clause} WHERE {self.primary_key} = ?"
        
        params = tuple(entity_data.values()) + (entity_id,)
        affected_rows = self.execute_non_query(query, params)
        
        return affected_rows > 0
    
    def delete(self, entity_id: int) -> bool:
        """
        Delete entity by ID
        
        Args:
            entity_id: Primary key value
            
        Returns:
            True if deletion successful, False otherwise
        """
        query = f"DELETE FROM {self.table_name} WHERE {self.primary_key} = ?"
        affected_rows = self.execute_non_query(query, (entity_id,))
        return affected_rows > 0
    
    def execute_custom_query(self, query: str, params: tuple = None) -> List[Dict]:
        """
        Execute custom SELECT query
        
        Args:
            query: Custom SQL query
            params: Query parameters (optional)
            
        Returns:
            List of dictionaries with query results
        """
        return self.execute_query(query, params)
    
    def execute_custom_command(self, query: str, params: tuple = None) -> int:
        """
        Execute custom DML command
        
        Args:
            query: Custom SQL command
            params: Query parameters (optional)
            
        Returns:
            Number of affected rows
        """
        return self.execute_non_query(query, params)