from importlib import import_module

MODEL_MODULES = (
    "app.models.account",
    "app.models.budget",
    "app.models.category",
    "app.models.goal",
    "app.models.parsed_page",
    "app.models.tag",
    "app.models.transaction",
    "app.models.user",
)


def load_models() -> None:
    for module_name in MODEL_MODULES:
        import_module(module_name)
