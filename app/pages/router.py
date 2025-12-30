from datetime import date

from fastapi import APIRouter, Depends, Query, Request
from fastapi.templating import Jinja2Templates

from app.hotels.dao import HotelDAO

router = APIRouter(prefix='/pages', tags=['Frontend'])
templates = Jinja2Templates(directory='app/templates')


@router.get('/hotels')
async def get_hotels_pages(
    request: Request,
    search: str | None = Query(None, description="Поиск по названию или месту"),
    date_from: date = Query(..., description="Дата заезда"),
    date_to: date = Query(..., description="Дата выезда")
):
    """
    Страница с отелями и количеством свободных комнат на указанные даты
    """
    hotels = await HotelDAO.find_hotels_with_available_rooms(
        search=search,
        date_from=date_from,
        date_to=date_to
    )
    return templates.TemplateResponse(
        name='hotels.html', 
        context={
            'request': request,
            'hotels': hotels,
            'date_from': date_from,
            'date_to': date_to,
            'search': search
        }
    )
