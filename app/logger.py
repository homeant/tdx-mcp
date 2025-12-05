import logging
import os
import pathlib
import sys
from logging.handlers import TimedRotatingFileHandler

# '%(asctime)s|%(levelname)s|%(name)s|%(module)s|%(funcName)s|%(message)s'
# "%(asctime)s|%(levelname)s|%(processName)s|%(threadName)s|%(thread)d|%(module)s|%(funcName)s|%(message)s"
_format = (
    "%(asctime)s|%(levelname)s|%(processName)s|%(threadName)s"
    "|%(thread)d|%(name)s|%(funcName)s:%(lineno)d|%(message)s"
)
FORMATTER = logging.Formatter(_format)


def _get_log_file_path():
    log_dir = os.getenv("LOG_DIR")

    if log_dir is None:
        cwd = pathlib.Path(__file__).parent.parent.resolve()
        log_dir = cwd.joinpath("logs").resolve()
    if not os.path.exists(log_dir):
        try:
            os.makedirs(log_dir)
        except FileExistsError:
            pass
    # LOG_BASE="/data/logs/$SERVICE_NAME/$HOSTNAME"
    app_env = os.getenv("SERVICE_ENV", "local")
    if app_env != "local":
        log_dir = f'/data/logs/{os.getenv("SERVICE_NAME", "")}/{os.getenv("HOSTNAME", "")}'
        if not os.path.exists(log_dir):
            try:
                os.makedirs(log_dir)
            except FileExistsError:
                pass
    log_file = f"{log_dir}/app.log"
    return log_file


def get_console_handler():
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(FORMATTER)
    return console_handler


def get_file_handler():
    file_handler = TimedRotatingFileHandler(
        _get_log_file_path(),
        when="H",  # 按小时切割
        interval=1,  # 每 1 小时
        encoding="utf-8",
        utc=False,  # 使用本地时间
    )
    file_handler.setFormatter(FORMATTER)
    return file_handler


LOG_CONSOLE_HANDLER = get_console_handler()
LOG_FILE_HANDLER = get_file_handler()


def init_logger(level=logging.INFO):
    root_logger = logging.getLogger()
    if root_logger.handlers:
        # 已初始化则跳过
        return root_logger
    root_logger.setLevel(level)
    root_logger.addHandler(LOG_CONSOLE_HANDLER)
    root_logger.addHandler(LOG_FILE_HANDLER)
    return root_logger
