from fastapi import APIRouter, Path, Query, HTTPException
from datetime import date
from app.hotels.rooms.dao import RoomDAO

router = APIRouter(prefix="/rooms", tags=['Номера'])
