"""Adaptadores de entrada: la capa que traduce HTTP <-> casos de uso.

Aquí (y SOLO aquí) viven FastAPI y Pydantic. Los routers no contienen lógica de
negocio: reciben una petición, la pasan al caso de uso y traducen el resultado
(o la excepción de dominio) a una respuesta HTTP.
"""
