import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from utils.logger import get_logger
import json
import os
from datetime import datetime

logger = get_logger(__name__)

@pytest.fixture(scope="function")
def driver(request):
    """
    Inicializa el WebDriver de Chrome, lo configura y lo cierra al finalizar el test.
    """
    logger.info("Iniciando el WebDriver de Chrome...")
    try:
        service = ChromeService(ChromeDriverManager().install())
        
        chrome_options = webdriver.ChromeOptions()
        chrome_options.add_argument("--start-maximized") 
        chrome_options.add_argument("--disable-gpu")
        
        driver = webdriver.Chrome(service=service, options=chrome_options)
        
        driver.implicitly_wait(10) 
        
        logger.info("WebDriver iniciado y configurado.")
        yield driver
        
    except Exception as e:
        logger.error(f"Error al inicializar el WebDriver: {e}")
        raise

    finally:
        logger.info("Cerrando el WebDriver.")
        if 'driver' in locals() and driver:
            driver.quit()

def pytest_exception_interact(node, call, report):
    """
    Hook de Pytest para capturar pantalla cuando un test falla y es de UI.
    """
    if report.failed and 'driver' in node.funcargs:
        driver = node.funcargs['driver']
        
        screenshot_dir = 'reports/screenshots'
        os.makedirs(screenshot_dir, exist_ok=True)
        
        test_name = node.name.replace('test_', '')
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{test_name}_FALLA_{timestamp}.png"
        filepath = os.path.join(screenshot_dir, filename)
        
        try:
            driver.save_screenshot(filepath)
            logger.error(f"Captura de pantalla guardada en: {filepath}")
            
            html = f'<div><img src="{filepath}" alt="Screenshot de Falla" style="width:300px;height:200px;" onclick="window.open(\'{filepath}\')"/></div>'
            report.extra = [('Falla Capturada', html)]
            
        except Exception as e:
            logger.error(f"No se pudo guardar la captura de pantalla: {e}")

@pytest.fixture(scope="session")
def test_data():
    """
    Lee y retorna los datos de prueba desde el archivo JSON.
    """
    data_path = os.path.join(os.path.dirname(__file__), 'data', 'test_users.json')
    try:
        with open(data_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        logger.info(f"Datos de prueba cargados exitosamente desde: {data_path}")
        return data
    except FileNotFoundError:
        logger.error(f"Error: Archivo de datos no encontrado en {data_path}")
        raise
    except json.JSONDecodeError:
        logger.error(f"Error: El archivo JSON está mal formado en {data_path}")
        raise