import functools
import time

def cache(max_size: int = 128):
    def decorator(func):
        _cache = {}
        _call_order = []

        @functools.wraps(func)
        def wrapper(*args):
            if args in _cache:
                print("cache hit")
                return _cache[args]
            
            print("cache miss")
            result = func(*args)
            _cache[args] = result
            _call_order.append(args)
            
            if len(_cache) > max_size:
                oldest = _call_order.pop(0)
                del _cache[oldest]
            return result
        
        wrapper.cache_info = lambda: {"size": len(_cache), "max_size": max_size}
        wrapper.cache_clear = lambda: (_cache.clear(), _call_order.clear())
        return wrapper
    return decorator

def rate_limit(max_calls: int, period: float = 60.0):
    def decorator(func):
        call_times = []
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            now = time.time()
            # Залишаємо лише виклики в межах періоду
            nonlocal call_times
            call_times = [t for t in call_times if now - t < period]
            if len(call_times) >= max_calls:
                raise RuntimeError("Перевищено ліміт викликів")
            call_times.append(now)
            return func(*args, **kwargs)
        return wrapper
    return decorator

def log(level: str = "INFO"):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            print(f"[{level}] Виклик {func.__name__}({args}, {kwargs})")
            start = time.perf_counter()
            try:
                result = func(*args, **kwargs)
                end = time.perf_counter()
                print(f"[{level}] {func.__name__} -> {result} (час: {end-start:.4f}с)")
                return result
            except Exception as e:
                print(f"[ERROR] Помилка у {func.__name__}: {e}")
                raise
        return wrapper
    return decorator

# Приклади застосування
@cache(max_size=64)
def fibonacci(n: int) -> int:
    if n < 2: return n
    return fibonacci(n - 1) + fibonacci(n - 2)

@rate_limit(max_calls=5, period=10.0)
def send_notification(message: str) -> str:
    return f"Надіслано: {message}"

@log(level="DEBUG")
def divide(a: float, b: float) -> float:
    return a / b

def main():
    print(f"Fib(30): {fibonacci(30)}")
    print(f"Cache info: {fibonacci.cache_info()}")
    
    for i in range(6):
        try:
            print(send_notification(f"Msg {i}"))
        except RuntimeError as e:
            print(e)
            
    divide(10, 3)
    try: divide(10, 0)
    except: pass

import functools

def auto_repr(cls):
    params = cls.__init__.__code__.co_varnames[1:]  # пропускаємо self
    def __repr__(self):
        vals = ", ".join(f"{p}={getattr(self, p)!r}" for p in params)
        return f"{cls.__name__}({vals})"
    cls.__repr__ = __repr__
    return cls

def frozen(cls):
    original_init = cls.__init__
    def __init__(self, *args, **kwargs):
        original_init(self, *args, **kwargs)
        super(cls, self).__setattr__("_frozen", True)
    
    def __setattr__(self, name, value):
        if getattr(self, "_frozen", False):
            raise AttributeError(f"Неможливо змінити атрибут '{name}': клас заморожений")
        super(cls, self).__setattr__(name, value)
    
    cls.__init__ = __init__
    cls.__setattr__ = __setattr__
    return cls

def log_methods(cls):
    for name, attr in cls.__dict__.items():
        if callable(attr) and not name.startswith("_"):
            @functools.wraps(attr)
            def wrapper(*args, **kwargs):
                print(f"Виклик методу: {name}")
                return attr(*args, **kwargs)
            setattr(cls, name, wrapper)
    return cls

# Приклади
@auto_repr
class Point:
    def __init__(self, x: float, y: float):
        self.x, self.y = x, y

@frozen
class ImmutableConfig:
    def __init__(self, host: str, port: int):
        self.host, self.port = host, port

@log_methods
class MathService:
    def add(self, a, b): return a + b

def main():
    print(repr(Point(3.0, 4.0)))
    
    cfg = ImmutableConfig("localhost", 8080)
    try: cfg.host = "remote"
    except AttributeError as e: print(f"Очікувана помилка: {e}")
    
    svc = MathService()
    svc.add(10, 20)