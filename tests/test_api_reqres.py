import pytest
import requests
import json
from utils.logger import get_logger

logger = get_logger(__name__)

# URL base para la API demo ReqRes.in
BASE_API_URL = "https://reqres.in/api"

@pytest.mark.api
def test_get_list_users_status_code():
    """
    Caso de Prueba 1 (GET): Verifica el código de estado de la lista de usuarios.
    """
    endpoint = f"{BASE_API_URL}/users?page=2"
    logger.info(f"Ejecutando test GET: {endpoint}")
    
    response = requests.get(endpoint)
    
    # Verificación de Código de Estado
    assert response.status_code == 200, f"FALLÓ: Se esperaba código 200, se obtuvo {response.status_code}"
    
    logger.info("PASÓ: Código de estado 200 verificado exitosamente.")
    

@pytest.mark.api
def test_validate_get_list_users_content():
    """
    Caso de Prueba (GET): Valida la estructura y el contenido de la respuesta.
    """
    endpoint = f"{BASE_API_URL}/users?page=2"
    logger.info(f"Ejecutando test GET para validación de contenido: {endpoint}")
    
    response = requests.get(endpoint)
    data = response.json()
    
    # 1. Validación de estructura JSON
    assert "page" in data, "FALLÓ: 'page' no está presente en la respuesta."
    assert "data" in data, "FALLÓ: 'data' (lista de usuarios) no está presente."
    assert isinstance(data["data"], list), "FALLÓ: 'data' no es una lista."
    
    # 2. Validación de contenido específico (al menos un usuario)
    assert len(data["data"]) > 0, "FALLÓ: La lista de usuarios está vacía."
    first_user = data["data"][0]
    assert all(key in first_user for key in ["id", "email", "first_name"]), "FALLÓ: Un usuario no tiene campos esenciales."
    
    logger.info("PASÓ: Estructura y contenido del GET validados correctamente.")


@pytest.mark.api
def test_post_create_new_user():
    """
    Caso de Prueba 2 (POST): Creación de un nuevo recurso.
    """
    endpoint = f"{BASE_API_URL}/users"
    payload = {
        "name": "Matias Tester",
        "job": "Framework Developer"
    }
    logger.info(f"Ejecutando test POST: {endpoint} con payload: {payload}")
    
    response = requests.post(endpoint, json=payload)
    data = response.json()
    
    # 1. Verificación de Código de Estado
    assert response.status_code == 201, f"FALLÓ: Se esperaba código 201 (Created), se obtuvo {response.status_code}"
    
    # 2. Verificación de contenido creado
    assert data["name"] == payload["name"], "FALLÓ: El nombre en la respuesta no coincide."
    assert "id" in data, "FALLÓ: No se retornó el ID del usuario creado."
    assert "createdAt" in data, "FALLÓ: No se retornó el timestamp de creación."
    
    logger.info(f"PASÓ: Nuevo usuario creado exitosamente con ID: {data.get('id')}")


@pytest.mark.api
def test_delete_user_and_verify_status_code():
    """
    Caso de Prueba 3 (DELETE): Elimina un recurso existente.
    """
    # Usaremos el ID 2 para este ejemplo de ReqRes
    user_id = 2
    endpoint = f"{BASE_API_URL}/users/{user_id}"
    logger.info(f"Ejecutando test DELETE para el usuario con ID: {user_id}")
    
    response = requests.delete(endpoint)
    
    # Verificación de Código de Estado
    # DELETE exitoso debe retornar 204 (No Content)
    assert response.status_code == 204, f"FALLÓ: Se esperaba código 204, se obtuvo {response.status_code}"
    
    # Verificación de que el cuerpo de la respuesta esté vacío
    assert response.text == "", "FALLÓ: El cuerpo de la respuesta DELETE no está vacío."
    
    logger.info("PASÓ: Recurso eliminado exitosamente con código 204.")

# --- Implementación Opcional: Encadenamiento de Peticiones ---

@pytest.mark.api
def test_chaining_create_and_get_user():
    """
    Caso de Prueba (Encadenamiento): Crea un usuario y luego usa su ID para obtenerlo (aunque ReqRes.in no
    persiste, la simulación de flujo es válida).
    """
    # 1. Crear Usuario (POST)
    create_endpoint = f"{BASE_API_URL}/users"
    payload = {"name": "Chain Test", "job": "Chained Process"}
    
    logger.info("INICIO ENCADENAMIENTO: Creando usuario POST...")
    create_response = requests.post(create_endpoint, json=payload)
    create_response.raise_for_status() # Lanza error si no es 2xx
    created_data = create_response.json()
    
    assert "id" in created_data, "FALLÓ: El usuario creado no tiene ID."
    
    # Extraer el ID para la siguiente petición
    user_id = created_data["id"]
    logger.info(f"Usuario creado con ID: {user_id}. Continuado con GET...")
    
    # 2. Obtener Usuario Creado (GET)
    get_endpoint = f"{BASE_API_URL}/users/{user_id}"
    get_response = requests.get(get_endpoint)
    
    # Para ReqRes, la simulación GET de un POST exitoso puede devolver 200 con un usuario simulado
    assert get_response.status_code == 200, f"FALLÓ: La petición GET encadenada no devolvió 200. Obtuvo: {get_response.status_code}"
    get_data = get_response.json()
    
    # 3. Validación Final
    # ReqRes.in devuelve el usuario simulado con el ID
    assert get_data["data"]["id"] == int(user_id), f"FALLÓ: ID recuperado ({get_data['data']['id']}) no coincide con ID creado ({user_id})."
    
    logger.info("FIN ENCADENAMIENTO: PASÓ el flujo de Crear y Obtener usuario.")