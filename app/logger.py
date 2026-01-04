import logging
from datetime import datetime
from typing import Dict

from pythonjsonlogger import jsonlogger
from app.config import settings
from pythonjsonlogger.json import JsonFormatter


logger = logging.getLogger()
logHandler = logging.StreamHandler()


class CustomJsonFormatter(JsonFormatter):
    def add_fields(self, log_data, record: logging.LogRecord, message_dict) -> None:
        super().add_fields(log_data, record, message_dict)
        if not log_data.get('timestamp'):
            now = datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%S.%fZ')
            log_data['timestamp'] = now

        if log_data.get('level'):
            log_data['level'] = log_data['level'].upper()
        else:
            log_data['level'] = record.levelname


formatter = CustomJsonFormatter(
    '%(timestamp)s %(level)s %(message)s %(module)s %(funcName)s'
)

logHandler.setFormatter(formatter)
logger.addHandler(logHandler)
logger.setLevel(settings.LOG_LEVEL)
