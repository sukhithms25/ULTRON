import logging
import sys

def setup_logging(level: int = logging.INFO):
    """
    Configures standard root logging configuration.
    """
    formatter = logging.Formatter(
        fmt='[%(asctime)s] [%(levelname)s] [%(name)s] - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)
    
    root = logging.getLogger()
    root.setLevel(level)
    
    # Remove existing handlers to avoid double logging
    for h in list(root.handlers):
        root.removeHandler(h)
        
    root.addHandler(handler)

def get_logger(name: str) -> logging.Logger:
    """
    Retrieves module-specific logger.
    """
    return logging.getLogger(name)

# Auto setup base root logging
setup_logging()
