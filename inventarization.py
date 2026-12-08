from pydantic import BaseModel  # type: ignore[reportMissingImports]

class InventoryCreate(BaseModel):
    number: str
    name: str
    writtenOff: bool = False

class InventoryItem(InventoryCreate):
    id: int