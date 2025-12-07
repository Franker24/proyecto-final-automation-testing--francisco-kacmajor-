import logging
import os

log_dir = 'logs'
if not os.path.exists(log_dir):
    os.makedirs(log_dir)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] (%(name)s): %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[
        logging.FileHandler(os.path.join(log_dir, 'execution.log'), mode='w'),
        logging.StreamHandler() 
    ]
)

def get_logger(name):
    """Retorna una instancia de logger para el nombre del módulo dado."""
    return logging.getLogger(name)

