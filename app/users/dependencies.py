from fastapi import HTTPException, Request


def get_token(request: Request):
    token = request.cookies.get('booking_access_token')
    if not token:
        raise HTTPException(status_code=401)
    else:
        return token


def get_current(token):
    return 'user'
