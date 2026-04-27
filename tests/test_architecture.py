import ast
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PACKAGE_ROOT = PROJECT_ROOT / "be_task_ca"


def python_files():
    return [
        path for path in PACKAGE_ROOT.rglob("*.py") if "__pycache__" not in path.parts
    ]


def imports_for(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(), filename=str(path))
    imports: set[str] = set()

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.add("." * node.level + node.module)

    return imports


def module_path(path: Path) -> str:
    return ".".join(path.relative_to(PACKAGE_ROOT).with_suffix("").parts)


def test_domain_layer_has_no_outer_framework_dependencies():
    forbidden = (
        "fastapi",
        "pydantic",
        "dependency_injector",
        "infrastructure",
        "repositories",
        "ports",
    )

    for path in python_files():
        if ".domain." not in f".{module_path(path)}.":
            continue

        imports = imports_for(path)

        assert not any(
            imported.startswith(forbidden_name) or forbidden_name in imported.split(".")
            for imported in imports
            for forbidden_name in forbidden
        ), f"{path} imports an outer-layer dependency: {imports}"


def test_application_layer_does_not_import_adapters_or_frameworks():
    forbidden = (
        "fastapi",
        "pydantic",
        "dependency_injector",
        "infrastructure",
        "api",
        "schema",
    )

    for path in python_files():
        if ".application." not in f".{module_path(path)}.":
            continue

        imports = imports_for(path)

        assert not any(
            imported.startswith(forbidden_name) or forbidden_name in imported.split(".")
            for imported in imports
            for forbidden_name in forbidden
        ), f"{path} imports an adapter/framework dependency: {imports}"


def test_cross_module_imports_only_happen_in_composition_or_integration():
    allowed_prefixes = ("container", "integration.")
    forbidden_pairs = {
        "user": ("be_task_ca.cart", "be_task_ca.item", "..cart", "..item"),
        "item": ("be_task_ca.cart", "be_task_ca.user", "..cart", "..user"),
        "cart": ("be_task_ca.item", "be_task_ca.user", "..item", "..user"),
    }

    for path in python_files():
        current_module = module_path(path)
        if current_module.startswith(allowed_prefixes):
            continue

        imports = imports_for(path)
        for module, forbidden_imports in forbidden_pairs.items():
            if not current_module.startswith(f"{module}."):
                continue

            assert not any(
                imported.startswith(forbidden_import)
                for imported in imports
                for forbidden_import in forbidden_imports
            ), f"{path} imports across module boundaries: {imports}"


def test_module_http_adapters_do_not_import_sibling_modules():
    sibling_imports = {
        "user": ("..cart", "..item", "be_task_ca.cart", "be_task_ca.item"),
        "item": ("..cart", "..user", "be_task_ca.cart", "be_task_ca.user"),
        "cart": ("..user", "..item", "be_task_ca.user", "be_task_ca.item"),
    }

    for module, forbidden_imports in sibling_imports.items():
        api_path = PACKAGE_ROOT / module / "api.py"
        source = api_path.read_text()

        assert not any(
            forbidden_import in source for forbidden_import in forbidden_imports
        ), f"{api_path} imports a sibling module"
