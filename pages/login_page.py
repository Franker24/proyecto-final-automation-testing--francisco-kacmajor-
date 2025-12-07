from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from utils.logger import get_logger

logger = get_logger(__name__)

class LoginPage:
    """
    Implementación del Page Object Model (POM) para la página de Login de SauceDemo.
    """

    # --- Constantes (Locators) ---
    BASE_URL = "https://www.saucedemo.com/"
    
    # Selectores de elementos
    USERNAME_INPUT = (By.ID, "user-name")
    PASSWORD_INPUT = (By.ID, "password")
    LOGIN_BUTTON = (By.ID, "login-button")
    ERROR_MESSAGE = (By.CSS_SELECTOR, 'h3[data-test="error"]')
    
    # Selector de elemento post-login (para validación)
    INVENTORY_HEADER = (By.CLASS_NAME, "app_logo")
    
    # --- Constructor ---
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(self.driver, 10)
        logger.info("Instancia de LoginPage creada.")

    # --- Métodos de Acción ---

    def navigate_to_login(self):
        """Navega a la URL de la página de Login."""
        self.driver.get(self.BASE_URL)
        logger.info(f"Navegando a la URL: {self.BASE_URL}")

    def enter_username(self, username):
        """Ingresa el nombre de usuario en el campo."""
        logger.info(f"Ingresando usuario: {username}")
        self.wait.until(EC.visibility_of_element_located(self.USERNAME_INPUT)).send_keys(username)

    def enter_password(self, password):
        """Ingresa la contraseña en el campo."""
        logger.info("Ingresando contraseña.")
        self.wait.until(EC.visibility_of_element_located(self.PASSWORD_INPUT)).send_keys(password)

    def click_login(self):
        """Hace clic en el botón de Login."""
        logger.info("Haciendo clic en el botón de Login.")
        self.wait.until(EC.element_to_be_clickable(self.LOGIN_BUTTON)).click()

    def login(self, username, password):
        """Flujo completo de login."""
        self.navigate_to_login()
        self.enter_username(username)
        self.enter_password(password)
        self.click_login()

    # --- Métodos de Validación/Verificación ---

    def is_login_successful(self):
        """Verifica si el login fue exitoso buscando un elemento de la página siguiente."""
        try:
            self.wait.until(EC.presence_of_element_located(self.INVENTORY_HEADER))
            logger.info("Verificación exitosa: Se encontró el encabezado de inventario.")
            return True
        except:
            logger.warning("Verificación fallida: No se encontró el encabezado de inventario.")
            return False

    def get_error_message(self):
        """Retorna el texto del mensaje de error."""
        try:
            error_element = self.wait.until(EC.visibility_of_element_located(self.ERROR_MESSAGE))
            error_text = error_element.text
            logger.info(f"Mensaje de error capturado: {error_text}")
            return error_text
        except:
            logger.error("No se pudo encontrar el mensaje de error.")
            return None