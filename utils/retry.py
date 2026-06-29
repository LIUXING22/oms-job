"""重试工具（基于 tenacity）"""

from tenacity import retry, stop_after_attempt, wait_exponential


def async_retry(max_attempts: int = 3, min_wait: int = 1, max_wait: int = 60):
    """异步重试装饰器"""
    return retry(
        stop=stop_after_attempt(max_attempts),
        wait=wait_exponential(multiplier=1, min=min_wait, max=max_wait),
        reraise=True,
    )
