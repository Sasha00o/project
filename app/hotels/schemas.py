from pydantic import BaseModel


class HotelInfo(BaseModel):
    image_id: int
    name: str
    location: str
    available_rooms: int
    services: dict
    rooms_quantity: int
