from typing import Optional

class Medicine:
    #Medicine domain model
    
    def __init__(
        self,
        medicine_id: Optional[int] = None,
        commercial_name: str = "",
        generic_name: Optional[str] = None,
        stock_quantity: int = 0,
        unit_price: float = 0.0,
        reorder_level: int = 10
    ):
        self.medicine_id = medicine_id
        self.commercial_name = commercial_name
        self.generic_name = generic_name
        self.stock_quantity = stock_quantity
        self.unit_price = unit_price
        self.reorder_level = reorder_level
    
    def needs_reorder(self) -> bool:
        """Check if medicine stock is below reorder level"""
        return self.stock_quantity <= self.reorder_level
    
    def is_out_of_stock(self) -> bool:
        """Check if medicine is out of stock"""
        return self.stock_quantity <= 0
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            'medicine_id': self.medicine_id,
            'commercial_name': self.commercial_name,
            'generic_name': self.generic_name,
            'stock_quantity': self.stock_quantity,
            'unit_price': self.unit_price,
            'reorder_level': self.reorder_level,
            'needs_reorder': self.needs_reorder(),
            'out_of_stock': self.is_out_of_stock()
        }
    
    @staticmethod
    def from_dict(data: dict) -> 'Medicine':
        """Create Medicine from dictionary"""
        return Medicine(
            medicine_id=data.get('Medicine_ID'),
            commercial_name=data.get('Commercial_Name', ''),
            generic_name=data.get('Generic_Name'),
            stock_quantity=data.get('Stock_Quantity', 0),
            unit_price=float(data.get('Unit_Price', 0.0)),
            reorder_level=data.get('Reorder_Level', 10)
        )
    
    def __repr__(self) -> str:
        return f"<Medicine(id={self.medicine_id}, name='{self.commercial_name}', stock={self.stock_quantity})>"
