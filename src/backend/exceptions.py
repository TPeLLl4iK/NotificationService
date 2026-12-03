from fastapi import HTTPException

class NotificationsPatternsException(Exception):
    detail = 'Непрдевиденная ошибка'

    def __init__(self, *args, **kwargs):
        super().__init__(self.detail, *args, **kwargs)


class ObjectNotFoundException(NotificationsPatternsException):
    detail = 'Объект не найден'

class NotificationNotFoundException(NotificationsPatternsException):
    detail = 'Уведомление не найдено'

class PatternNotFoundException(NotificationsPatternsException):
    detail = 'Паттерн(ы) не найден'

class UserNotFoundException(NotificationsPatternsException):
    detail = 'Пользователь не найден'

class UsernameTelegramException(NotificationsPatternsException):
    detail = 'Пользователя с таким username не существует'

class NotificationsPatternsHTTPException(HTTPException):
    status_code = 500
    detail = 'Непредвиденная ошибка'

    def __init__(self):
        super().__init__(status_code=self.status_code, detail=self.detail)

class PatternNotFoundHTTPException(NotificationsPatternsHTTPException):
    status_code = 404
    detail = 'Паттерн(ы) не найден'

class NotificationNotFoundHTTPException(NotificationsPatternsHTTPException):
    status_code = 404
    detail = 'Уведомление не найдено'

class UserNotFoundHTTPException(NotificationNotFoundHTTPException):
    status_code = 404
    detail = 'Пользователь не найден'
