from datetime import date

from fastapi import APIRouter, HTTPException, Path, Query

from app.hotels.rooms.dao import RoomDAO

router = APIRouter(prefix="/rooms", tags=['Номера'])
