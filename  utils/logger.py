import logging
from datetime import datetime


def setup_logger(name: str = "SmartSearch"):
    """配置日志"""
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    # 控制台输出
    console = logging.StreamHandler()
    console.setLevel(logging.INFO)
    console.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))

    # 文件输出（可选）
    file_handler = logging.FileHandler(f"logs/agent_{datetime.now():%Y%m%d}.log")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))

    logger.addHandler(console)
    logger.addHandler(file_handler)

    return logger