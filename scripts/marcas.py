"""Marca visible de un producto. LED y PRO mezclan marcas: salen del nombre; los demás prefijos, de pendientes_foto.MARCA."""
import re

POR_NOMBRE = {
    'PRO': ([(r'BI PRO', 'Bi Pro'), (r'MEGA PLEX', 'Mega Plex'), (r'NITRO TECH', 'Nitro Tech'), (r'1UP', '1UP')], ''),
    'LED': ([(r'ARAWAK|^ARA ', 'Arawak'), (r'SUNDARK', 'Sundark')], 'Ledmar'),
}


def marca(codigo, nombre):
    from pendientes_foto import MARCA
    if codigo[:3] not in POR_NOMBRE: return MARCA[codigo[:3]]
    reglas, resto = POR_NOMBRE[codigo[:3]]
    return next((m for r, m in reglas if re.search(r, nombre.upper())), resto)
