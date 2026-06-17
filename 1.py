from abc import abstractmethod

class PluginMeta(type):
    _registry: dict[str, type] = {}
    REQUIRED_ATTRS = ("name", "version")

    def __new__(mcs, cls_name: str, bases: tuple, namespace: dict):
        cls = super().__new__(mcs, cls_name, bases, namespace)
        
        # Ігноруємо базовий клас, оскільки він не має name/version
        if bases:
            for attr in mcs.REQUIRED_ATTRS:
                if not hasattr(cls, attr):
                    raise TypeError(f"Клас {cls_name} повинен мати атрибут '{attr}'")
            
            mcs._registry[cls.name] = cls
            
        return cls

    @classmethod
    def get_registry(mcs) -> dict[str, type]:
        return mcs._registry.copy()

    @classmethod
    def create_plugin(mcs, plugin_name: str):
        if plugin_name not in mcs._registry:
            raise ValueError(f"Плагін {plugin_name} не знайдено.")
        return mcs._registry[plugin_name]()

class BasePlugin(metaclass=PluginMeta):
    @abstractmethod
    def execute(self, data: str) -> str:
        return data

class UpperPlugin(BasePlugin):
    name, version = "upper", "1.0"
    def execute(self, data: str) -> str: return data.upper()

class ReversePlugin(BasePlugin):
    name, version = "reverse", "1.0"
    def execute(self, data: str) -> str: return data[::-1]

class CensorPlugin(BasePlugin):
    name, version = "censor", "1.1"
    def execute(self, data: str) -> str: return data.replace("Світ", "***")

# Динамічне створення через type()
HashPlugin = type("HashPlugin", (BasePlugin,), {
    "name": "hash",
    "version": "2.0",
    "execute": lambda self, data: str(hash(data))
})

def main():
    print("Зареєстровані плагіни:")
    for name, cls in PluginMeta.get_registry().items():
        print(f"  {name} (v{cls.version}): {cls.__name__}")

    test_data = "Привіт Світ"
    print("\nВиконання плагінів:")
    for name in PluginMeta.get_registry():
        plugin = PluginMeta.create_plugin(name)
        print(f"  {name}: {plugin.execute(test_data)}")

    print("\nПеревірка валідації:")
    try:
        class BadPlugin(BasePlugin): name = "bad"
    except TypeError as e:
        print(f"  Очікувана помилка: {e}")

if __name__ == "__main__":
    main()

class ValidatedField:
    def __init__(self, expected_type: type, min_value=None, max_value=None):
        self.expected_type = expected_type
        self.min_value = min_value
        self.max_value = max_value
        self.name = None

    def __set_name__(self, owner, name):
        self.name = f"_{name}"

    def __get__(self, obj, objtype=None):
        return getattr(obj, self.name, None)

    def __set__(self, obj, value):
        if not isinstance(value, self.expected_type):
            raise TypeError(f"Поле {self.name.lstrip('_')} має бути {self.expected_type.__name__}")
        if self.min_value is not None and value < self.min_value:
            raise ValueError(f"Значення менше за мінімум {self.min_value}")
        if self.max_value is not None and value > self.max_value:
            raise ValueError(f"Значення більше за максимум {self.max_value}")
        setattr(obj, self.name, value)

class ConfigSection:
    _sections: dict[str, type] = {}

    def __init_subclass__(cls, section_name: str = "", **kwargs):
        super().__init_subclass__(**kwargs)
        if section_name:
            cls._sections[section_name] = cls

    @classmethod
    def get_section(cls, name: str):
        return cls._sections.get(name)

    @classmethod
    def list_sections(cls):
        return list(cls._sections.keys())

class DatabaseConfig(ConfigSection, section_name="database"):
    host = ValidatedField(str)
    port = ValidatedField(int, 1, 65535)
    max_connections = ValidatedField(int, 1, 1000)

    def __init__(self, host, port, max_connections):
        self.host, self.port, self.max_connections = host, port, max_connections

class LoggingConfig(ConfigSection, section_name="logging"):
    level = ValidatedField(str)
    max_file_size_mb = ValidatedField(int, 1, 1024)

    def __init__(self, level, max_file_size_mb):
        self.level, self.max_file_size_mb = level, max_file_size_mb

def main():
    print(f"Зареєстровані секції: {ConfigSection.list_sections()}")
    
    db = DatabaseConfig("localhost", 5432, 100)
    print(f"DatabaseConfig: host={db.host}, port={db.port}")

    print("\nТест валідації:")
    try:
        db.port = "8080" # Спроба передати str замість int
    except TypeError as e:
        print(f"TypeError: {e}")
        
    try:
        db.max_connections = 9999 # Поза межами діапазону
    except ValueError as e:
        print(f"ValueError: {e}")

if __name__ == "__main__":
    main()