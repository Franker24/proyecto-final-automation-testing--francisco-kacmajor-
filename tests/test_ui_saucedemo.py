import pytest
from pages.login_page import LoginPage
from utils.logger import get_logger

logger = get_logger(__name__)


@pytest.mark.ui
@pytest.mark.parametrize("user_key", ["standard_user", "invalid_user", "locked_out_user"])
def test_login_scenarios(driver, test_data, user_key):
    """
    Caso de Prueba 1, 2 y 3: Pruebas de Login parametrizadas (Exitoso, Inválido, Bloqueado).
    """
    user_data = test_data[user_key]
    username = user_data["username"]
    password = user_data["password"]
    expected_success = user_data["expected_result"]

    logger.info(f"Ejecutando test de login para el usuario: {username}")
    login_page = LoginPage(driver)
    
    # Acción: Intentar login
    login_page.login(username, password)
    
    # Verificación
    if expected_success:
        assert login_page.is_login_successful() == True, f"FALLÓ: Se esperaba éxito para {username}, pero falló."
        logger.info(f"PASÓ: Login exitoso para {username}.")
    else:
        assert login_page.is_login_successful() == False, f"FALLÓ: Se esperaba falla para {username}, pero fue exitoso."
        error_message = login_page.get_error_message()
        if user_key == "locked_out_user":
            expected_error = "Epic sadface: Sorry, this user has been locked out."
            assert expected_error in error_message, f"FALLÓ: Mensaje de error incorrecto para usuario bloqueado. Obtenido: {error_message}"
        elif user_key == "invalid_user":
            expected_error = "Epic sadface: Username and password do not match"
            assert expected_error in error_message, f"FALLÓ: Mensaje de error incorrecto para credenciales inválidas. Obtenido: {error_message}"
        
        logger.info(f"PASÓ: Login fallido esperado para {username}.")


@pytest.mark.ui
def test_add_item_to_cart_flow(driver, test_data):
    """
    Caso de Prueba 4: Flujo de Navegación y Añadir Producto al Carrito.
    Nota: Se utiliza el POM de Login para el pre-requisito.
    """
    logger.info("Ejecutando test: Añadir Producto al Carrito.")
    
    # Setup - Login Exitoso
    user_data = test_data["standard_user"]
    login_page = LoginPage(driver)
    login_page.login(user_data["username"], user_data["password"])
    assert login_page.is_login_successful(), "Pre-requisito fallido: No se pudo iniciar sesión."

    # Se asume que en este punto estamos en la página de Inventario
    
    # Locators para la página de Inventario (se podrían mover a un nuevo POM si fuera necesario)
    ADD_TO_CART_BUTTON = (By.ID, "add-to-cart-sauce-labs-backpack")
    SHOPPING_CART_BADGE = (By.CLASS_NAME, "shopping_cart_badge")
    
    # 1. Añadir un producto
    logger.info("Añadiendo 'Sauce Labs Backpack' al carrito.")
    driver.find_element(*ADD_TO_CART_BUTTON).click()
    
    # 2. Verificar que el badge del carrito se actualiza
    badge_text = driver.find_element(*SHOPPING_CART_BADGE).text
    assert badge_text == "1", "El badge del carrito no muestra '1'."
    
    logger.info("PASÓ: Producto añadido al carrito correctamente.")


@pytest.mark.ui
def test_basic_checkout_flow(driver, test_data):
    """
    Caso de Prueba 5: Flujo de Checkout Básico (requiere un producto en el carrito).
    """
    logger.info("Ejecutando test: Flujo Básico de Checkout.")
    
    # Setup - Login y Añadir Producto
    user_data = test_data["standard_user"]
    login_page = LoginPage(driver)
    login_page.login(user_data["username"], user_data["password"])
    assert login_page.is_login_successful(), "Pre-requisito fallido: No se pudo iniciar sesión."
    
    # Añadir producto (Reutilizando logic para tener algo que comprar)
    driver.find_element(By.ID, "add-to-cart-sauce-labs-bike-light").click()
    
    # Locators de Checkout
    SHOPPING_CART_LINK = (By.CLASS_NAME, "shopping_cart_link")
    CHECKOUT_BUTTON = (By.ID, "checkout")
    FIRST_NAME_INPUT = (By.ID, "first-name")
    LAST_NAME_INPUT = (By.ID, "last-name")
    ZIP_CODE_INPUT = (By.ID, "postal-code")
    CONTINUE_BUTTON = (By.ID, "continue")
    FINISH_BUTTON = (By.ID, "finish")
    COMPLETE_HEADER = (By.CLASS_NAME, "complete-header")
    
    # 1. Ir al carrito
    driver.find_element(*SHOPPING_CART_LINK).click()
    
    # 2. Click en Checkout
    driver.find_element(*CHECKOUT_BUTTON).click()
    
    # 3. Ingresar información
    driver.find_element(*FIRST_NAME_INPUT).send_keys("Test")
    driver.find_element(*LAST_NAME_INPUT).send_keys("User")
    driver.find_element(*ZIP_CODE_INPUT).send_keys("12345")
    
    # 4. Continuar
    driver.find_element(*CONTINUE_BUTTON).click()
    
    # 5. Finalizar la compra
    driver.find_element(*FINISH_BUTTON).click()
    
    # 6. Verificación de éxito
    completion_message = driver.find_element(*COMPLETE_HEADER).text
    assert "Thank You for Your Order!" in completion_message, "El mensaje de confirmación de compra no fue el esperado."
    
    logger.info("PASÓ: Flujo de checkout completado exitosamente.")