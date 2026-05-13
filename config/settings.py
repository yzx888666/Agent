import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """配置管理"""
    # API配置
    DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
    OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.deepseek.com")
    MODEL_NAME = os.getenv("MODEL_NAME", "deepseek-chat")

    # Agent配置
    MAX_ITERATIONS = int(os.getenv("MAX_ITERATIONS", "5"))
    TEMPERATURE = float(os.getenv("TEMPERATURE", "0.7"))

    # 搜索配置
    SEARCH_MAX_RESULTS = int(os.getenv("SEARCH_MAX_RESULTS", "5"))

    @classmethod
    def validate(cls):
        """验证必要配置"""
        if not cls.DEEPSEEK_API_KEY:
            raise ValueError("请在.env中设置DEEPSEEK_API_KEY")
        return True


settings = Settings()