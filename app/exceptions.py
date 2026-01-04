from fastapi import HTTPException, status

# class BookingException(HTTPException):
#     status_code = 500
#     detail = ''

#     def __init__(self):
#         super().__init__(status_code=self.status_code, detail=self.detail)


# class UsersAlreadyExistsException(BookingException):
#     status_code = status.HTTP_409_CONFLICT,
#     detail = 'Пользователь уже существует'


# class IncorrectEmailOrPasswordException(BookingException):
#     status_code = status.HTTP_401_UNAUTHORIZED,
#     detail = 'Неверный email или пароль'


# class TokenExpiredException(BookingException):
#     status_code = status.HTTP_401_UNAUTHORIZED,
#     detail = 'Токен истёк'


# class TokenAbsendException(BookingException):
#     status_code = status.HTTP_401_UNAUTHORIZED,
#     detail = 'Токен отсутствует'


# class IncorrectTokenFormatException(BookingException):
#     status_code = status.HTTP_401_UNAUTHORIZED,
#     detail = 'Неверный формат токена'


# class UserIsNotPresentException(BookingException):
#     status_code = status.HTTP_401_UNAUTHORIZED
UsersAlreadyExistsException = HTTPException(status_code=status.HTTP_409_CONFLICT,
                                            detail='Пользователь уже существует')
IncorrectEmailOrPasswordException = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED, detail='Неверный email или пароль'
)
TokenExpiredException = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED, detail='Токен истёк'
)
TokenAbsendException = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                                     detail='Токен отсутствует'
                                     )
IncorrectTokenFormatException = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                                              detail='Токен отсутствует'
                                              )
UserIsNotPresentException = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED)
RoomCannotBeBooked = HTTPException(status_code=status.HTTP_409_CONFLICT,
                                   detail="Не осталось свободных номеров")

CheckoutDateBeforeCheckinDateError = HTTPException(
    status_code=status.HTTP_400_BAD_REQUEST, detail="Дата выезда должна быть позже даты заезда")

CheckinCheckoutDateRangeExceeds30DaysError = HTTPException(
    status_code=status.HTTP_400_BAD_REQUEST, detail='Разница между датой заезда и выезда должна быть не больше 30 дней.')

CannotAddDataToDatabase = HTTPException(
    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Не удалось добавить запись"
)

CannotProcessCSV = HTTPException(
    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Не удалось обработать CSV файл")
