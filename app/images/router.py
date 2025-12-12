from fastapi import UploadFile
from fastapi import APIRouter
import shutil
router = APIRouter(prefix='/images', tags=['Загрузка картинок'])


@router.post('/hotels')
async def add_hotels_images(name: int, file: UploadFile):
    try:
        with open(f'app/static/images/{name}.webp', 'wb+') as file_object:
            shutil.copyfileobj(file.file, file_object)
    finally:
        file.file.close()
