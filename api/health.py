import logging

from django.db import connection
from django.http import JsonResponse

logger = logging.getLogger(__name__)


def health_check(request):
    """200 solo si la base de datos responde; 503 en caso contrario."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except Exception as exc:  # noqa: BLE001
        logger.error("health_check db=down error=%s", exc)
        return JsonResponse({"status": "unhealthy", "database": "down"}, status=503)

    return JsonResponse({"status": "healthy", "database": "up"}, status=200)
