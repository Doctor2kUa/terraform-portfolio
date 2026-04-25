from http_request_managers.httpx_clients_manager import HTTPXClientsManager
from http_request_managers.httpx_manager import HTTPXManager
from http_request_managers.httpx_manager_settings import HTTPX_MANAGER_SETTINGS
from http_request_managers.utils.date_time_utils_base import DateTimeUtils

date_time_utils = DateTimeUtils(app_time_zone="UTC")
httpx_manager = HTTPXManager(
    httpx_clients_manager=HTTPXClientsManager(
        pool_min_size=HTTPX_MANAGER_SETTINGS.POOL_MIN_SIZE,
        pool_max_size=HTTPX_MANAGER_SETTINGS.POOL_MAX_SIZE,
        client_request_count_limit=HTTPX_MANAGER_SETTINGS.CLIENT_REQUEST_COUNT_LIMIT,
        client_expire_time_sec=HTTPX_MANAGER_SETTINGS.CLIENT_EXPIRE_TIME_SECONDS,
        date_time_utils=date_time_utils,
    ),
)
