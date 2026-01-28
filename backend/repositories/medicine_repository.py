# ============================================
# repositories/medicine_repository.py
# ============================================
"""
Medicine Repository
Handles medicine inventory database operations

SOLID: Single Responsibility - Only medicine data access
"""

from typing import List, Dict, Optional
from repositories.base_repository import BaseRepository


class MedicineRepository(BaseRepository):
    """Repository for Medicine entity"""
    
    def __init__(self):
        super().__init__(table_name='Medicines', primary_key='Medicine_ID')
    
    def get_by_name(self, name: str) -> Optional[Dict]:
        """Find medicine by commercial or generic name"""
        query = """
            SELECT * FROM Medicines 
            WHERE Commercial_Name LIKE ? OR Generic_Name LIKE ?
        """
        search = f"%{name}%"
        results = self.execute_custom_query(query, (search, search))
        return results[0] if results else None
    
    def get_low_stock_medicines(self) -> List[Dict]:
        """Get medicines below reorder level"""
        query = """
            SELECT * FROM Medicines 
            WHERE Stock_Quantity <= Reorder_Level
            ORDER BY Stock_Quantity
        """
        return self.execute_custom_query(query)
    
    def get_out_of_stock_medicines(self) -> List[Dict]:
        """Get medicines that are out of stock"""
        query = """
            SELECT * FROM Medicines 
            WHERE Stock_Quantity = 0
            ORDER BY Commercial_Name
        """
        return self.execute_custom_query(query)
    
    def update_stock(self, medicine_id: int, quantity_change: int) -> bool:
        """
        Update medicine stock quantity
        
        Args:
            medicine_id: Medicine ID
            quantity_change: Positive for addition, negative for dispensing
            
        Returns:
            True if updated successfully
        """
        query = """
            UPDATE Medicines 
            SET Stock_Quantity = Stock_Quantity + ?
            WHERE Medicine_ID = ? AND Stock_Quantity + ? >= 0
        """
        affected = self.execute_custom_command(
            query, 
            (quantity_change, medicine_id, quantity_change)
        )
        return affected > 0
    
    def search_medicines(self, search_term: str) -> List[Dict]:
        """Search medicines by any field"""
        query = """
            SELECT * FROM Medicines 
            WHERE Commercial_Name LIKE ? OR Generic_Name LIKE ?
            ORDER BY Commercial_Name
        """
        pattern = f"%{search_term}%"
        return self.execute_custom_query(query, (pattern, pattern))
    
    def get_inventory_value(self) -> float:
        """Calculate total inventory value"""
        query = """
            SELECT SUM(Stock_Quantity * Unit_Price) as Total_Value 
            FROM Medicines
        """
        result = self.execute_custom_query(query)[0]
        return float(result['Total_Value'] or 0.0)