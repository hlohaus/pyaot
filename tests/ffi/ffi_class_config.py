import builtins
from typing import Optional


class AppConfig:
    ignore_cookie_files: bool = False
    model: Optional[str] = None
    gui: bool = False

    @classmethod
    def set_config(cls, **data):
        for key, value in data.items():
            if value is not None:
                setattr(cls, key, value)


print(AppConfig.ignore_cookie_files, AppConfig.gui)
AppConfig.set_config(ignore_cookie_files=True, gui=True, model="m")
print(AppConfig.ignore_cookie_files, AppConfig.gui, AppConfig.model)
# Foreign view of the native class (wrapper class in sys.modules):
print(builtins.getattr(AppConfig, "ignore_cookie_files"))
builtins.setattr(AppConfig, "gui", False)
print(AppConfig.gui)
