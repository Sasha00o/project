from pydantic import BaseModel, ConfigDict


class HotelInfo(BaseModel):
    image_id: int
    name: str
    location: str
    available_rooms: int
    services: dict
    rooms_quantity: int

    model_config = ConfigDict(
        from_attributes=True
    )
