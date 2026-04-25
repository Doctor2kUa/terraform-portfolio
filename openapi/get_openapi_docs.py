#!/usr/bin/env python3
"""
OpenAPI Generator for Function Services

This script scans function directories, imports their schemas and main functions,
and generates OpenAPI 3.0.3 specification.
"""

import json
import os
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Type

import yaml
from pydantic import BaseModel


@dataclass
class FunctionMetadata:
    """Metadata for a function service"""

    name: str
    description: str
    input_schema: Type[BaseModel]
    output_schema: Type[BaseModel]
    main_func: callable


def fix_openapi_schema_refs(schema: dict, function_name: str = None) -> dict:
    """Fix $ref paths and remove type: null"""

    def replace_refs(obj):
        if isinstance(obj, dict):
            new_obj = {}
            for k, v in obj.items():
                if k == "$ref" and isinstance(v, str) and v.startswith("#/$defs/"):
                    # Change path with adding prefix
                    ref_name = v.replace("#/$defs/", "")
                    if function_name:
                        new_ref = f"#/components/schemas/{function_name}_{ref_name}"
                    else:
                        new_ref = f"#/components/schemas/{ref_name}"
                    new_obj[k] = new_ref
                elif k == "type" and v == "null":
                    continue
                else:
                    new_obj[k] = replace_refs(v)

            if "type" not in new_obj and any(
                (isinstance(v, str) and v == "null")
                or (isinstance(v, dict) and v.get("type") == "null")
                for v in obj.values()
            ):
                new_obj["nullable"] = True
            return new_obj
        elif isinstance(obj, list):
            return [replace_refs(i) for i in obj]
        return obj

    return replace_refs(schema)


class OpenAPIGenerator:
    """Generates OpenAPI specification from function services"""

    def __init__(self, functions_dir: str = "develop_functions"):
        # Use absolute path to avoid confusion
        self.functions_dir = Path(functions_dir).resolve()
        self.original_cwd = Path.cwd()
        self.openapi_spec = {
            "openapi": "3.0.3",
            "info": {
                "title": "Function Services API",
                "version": "1.0.0",
                "description": "Auto-generated API documentation for function services",
            },
            "paths": {},
            "components": {"schemas": {}},
        }

    def get_function_directories(self) -> List[Path]:
        """Get all function directories"""
        if not self.functions_dir.exists():
            raise FileNotFoundError(f"Directory {self.functions_dir} not found")

        function_dirs = []
        for d in self.functions_dir.iterdir():
            if d.is_dir():
                services_path = d / "main.py"
                print(f"Checking: {services_path}")  # Debug output
                if services_path.exists():
                    function_dirs.append(d)
                else:
                    print(f"main.py not found in {d.name}")

        return function_dirs

    def clear_all_modules_cache(self):
        """Clear ALL module cache to prevent conflicts"""
        # Get list of all modules to remove (copy to avoid modification during iteration)
        modules_to_remove = list(sys.modules.keys())

        # Keep only essential system modules
        essential_modules = {
            "sys",
            "os",
            "builtins",
            "__main__",
            "importlib",
            "importlib.util",
            "importlib._bootstrap",
            "importlib._bootstrap_external",
            "types",
            "collections",
            "collections.abc",
            "_collections_abc",
            "operator",
            "_operator",
            "keyword",
            "heapq",
            "_heapq",
            "itertools",
            "reprlib",
            "_thread",
            "threading",
            "time",
            "_time",
            "math",
            "_math",
            "json",
            "yaml",
            "pathlib",
            "typing",
            "dataclasses",
            "pydantic",
            "pydantic.main",
            "pydantic.fields",
            "pydantic.typing",
            "pydantic._internal",
            "subprocess",
            "re",
            "_re",
            "sre_compile",
            "sre_parse",
            "sre_constants",
            "functools",
            "_functools",
            "weakref",
            "_weakref",
            "abc",
            "_abc",
            "io",
            "_io",
            "codecs",
            "_codecs",
            "encodings",
            "encodings.utf_8",
            "locale",
            "_locale",
        }

        for module_name in modules_to_remove:
            # Keep essential modules and current script
            if (
                not any(
                    module_name.startswith(essential) for essential in essential_modules
                )
                and module_name != __name__
                and not module_name.startswith("_frozen_importlib")
            ):
                try:
                    del sys.modules[module_name]
                except KeyError:
                    pass  # Already removed

    def create_isolated_import_script(self, function_dir: Path) -> str:
        """Create a script to import function components in isolation"""
        script_content = f"""
import sys
import os
from pathlib import Path
import pickle
import traceback

# Change to function directory for isolated imports
function_dir = Path("{function_dir}")
os.chdir(function_dir)

# Add only current directory to Python path (as first entry)
sys.path.insert(0, str(function_dir))

try:
    # Check what files exist in the directory
    available_files = [f.name for f in function_dir.glob("*.py")]
    print(f"Available Python files: {{available_files}}")
    
    # Import main module first
    if "main.py" not in available_files:
        raise FileNotFoundError("main.py not found in function directory")
    
    import main
    
    # Check if main_func exists
    if not hasattr(main, 'main_func'):
        raise AttributeError("main_func not found in main.py")
    
    main_func = main.main_func
    
    # Try to find schemas - either in separate file or in main.py
    input_schema = None
    output_schema = None
    
    # First try to import from schemas.py if it exists
    if "schemas.py" in available_files:
        try:
            import schemas
            if hasattr(schemas, 'InputDataSchema'):
                input_schema = schemas.InputDataSchema
            if hasattr(schemas, 'OutputDataSchema'):
                output_schema = schemas.OutputDataSchema
        except Exception as e:
            print(f"Warning: Could not import from schemas.py: {{e}}")
    
    # If not found in schemas.py, try to find in main.py
    if input_schema is None and hasattr(main, 'InputDataSchema'):
        input_schema = main.InputDataSchema
    if output_schema is None and hasattr(main, 'OutputDataSchema'):
        output_schema = main.OutputDataSchema
    
    # Final check for required schemas
    if input_schema is None:
        raise AttributeError("InputDataSchema not found in either schemas.py or main.py")
    if output_schema is None:
        raise AttributeError("OutputDataSchema not found in either schemas.py or main.py")
    
    # Get function description from docstring
    description = ""
    if main_func.__doc__:
        description = main_func.__doc__.strip()
    
    # Prepare data for serialization
    result_data = {{
        'name': function_dir.name,
        'description': description,
        'input_schema_json': input_schema.model_json_schema(),
        'output_schema_json': output_schema.model_json_schema(),
        'success': True,
        'error': None
    }}
    
    # Save result to temporary file
    import tempfile
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        import json
        json.dump(result_data, f)
        temp_file = f.name
    
    print(f"SUCCESS:{{temp_file}}")
    
except Exception as e:
    # Save error to temporary file
    import tempfile
    error_data = {{
        'success': False,
        'error': str(e),
        'traceback': traceback.format_exc()
    }}
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        import json
        json.dump(error_data, f)
        temp_file = f.name
    
    print(f"ERROR:{{temp_file}}")
"""
        return script_content

    def import_function_components(
        self, function_dir: Path
    ) -> Optional[FunctionMetadata]:
        """Import components from a function directory using subprocess isolation"""
        function_name = function_dir.name

        try:
            # Clear module cache before processing
            self.clear_all_modules_cache()

            # Create isolated import script
            script_content = self.create_isolated_import_script(function_dir)

            # Write script to temporary file
            with tempfile.NamedTemporaryFile(
                mode="w", suffix=".py", delete=False
            ) as script_file:
                script_file.write(script_content)
                script_path = script_file.name

            try:
                # Execute script in subprocess for complete isolation
                result = subprocess.run(
                    [sys.executable, script_path],
                    capture_output=True,
                    text=True,
                    cwd=self.original_cwd,  # Execute from original directory
                    timeout=30,  # 30 second timeout
                )

                if result.returncode == 0:
                    # Parse output to get result file path
                    output_lines = result.stdout.strip().split("\n")
                    result_line = None

                    for line in output_lines:
                        if line.startswith("SUCCESS:") or line.startswith("ERROR:"):
                            result_line = line
                            break

                    if not result_line:
                        raise Exception(
                            f"No result line found in output: {result.stdout}"
                        )

                    status, temp_file_path = result_line.split(":", 1)

                    # Read result from temporary file
                    try:
                        with open(temp_file_path, "r") as f:
                            data = json.load(f)

                        # Clean up temp file
                        os.unlink(temp_file_path)

                        if data["success"]:
                            # Reconstruct Pydantic models from JSON schema
                            # We'll store schemas as raw JSON and convert them later
                            return FunctionMetadata(
                                name=data["name"],
                                description=data["description"],
                                input_schema=data["input_schema_json"],  # Store as dict
                                output_schema=data[
                                    "output_schema_json"
                                ],  # Store as dict
                                main_func=None,  # We don't need the actual function
                            )
                        else:
                            raise Exception(f"Import failed: {data['error']}")

                    except Exception as e:
                        # Clean up temp file on error
                        try:
                            os.unlink(temp_file_path)
                        except Exception:
                            pass
                        raise e

                else:
                    error_msg = (
                        f"Script execution failed with return code {result.returncode}"
                    )
                    if result.stderr:
                        error_msg += f"\nStderr: {result.stderr}"
                    if result.stdout:
                        error_msg += f"\nStdout: {result.stdout}"
                    raise Exception(error_msg)

            finally:
                # Clean up script file
                try:
                    os.unlink(script_path)
                except Exception:
                    pass

        except Exception as e:
            print(f"Error importing from {function_name}: {e}")
            import traceback

            traceback.print_exc()
            raise Exception(
                f"Error importing from {function_name}: {e}. If you want to generate anyway, comment this exception <----------------------"
            )
            return None

    def schema_dict_to_openapi_schema(
        self, schema_dict: dict, function_name: str
    ) -> Dict[str, Any]:
        """Convert schema dictionary to OpenAPI schema"""
        try:
            # Move definitions с префиксом имени функции
            if "$defs" in schema_dict:
                for def_name, def_schema in schema_dict["$defs"].items():
                    # Add prefix
                    prefixed_name = f"{function_name}_{def_name}"
                    self.openapi_spec["components"]["schemas"][prefixed_name] = (
                        fix_openapi_schema_refs(def_schema, function_name)
                    )
                del schema_dict["$defs"]

            # Fix refs and null types
            schema_dict = fix_openapi_schema_refs(schema_dict, function_name)

            return schema_dict
        except Exception as e:
            print(f"Error converting schema dict to OpenAPI schema: {e}")
            return {"type": "object"}

    def generate_path_spec(self, metadata: FunctionMetadata) -> Dict[str, Any]:
        """Generate OpenAPI path specification for a function"""

        # Convert schemas (now they are dicts, not Pydantic models)
        input_schema = self.schema_dict_to_openapi_schema(
            metadata.input_schema, metadata.name
        )
        output_schema = self.schema_dict_to_openapi_schema(
            metadata.output_schema, metadata.name
        )

        # Store schemas in components с уникальными именами
        input_schema_name = f"{metadata.name}_Input"
        output_schema_name = f"{metadata.name}_Output"

        self.openapi_spec["components"]["schemas"][input_schema_name] = input_schema
        self.openapi_spec["components"]["schemas"][output_schema_name] = output_schema

        # Create path specification
        path_spec = {
            "post": {
                "summary": f"Execute {metadata.name} function",
                "description": metadata.description
                or f"Execute the {metadata.name} function",
                "operationId": f"execute_{metadata.name}",
                "tags": [metadata.name],
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {
                                "$ref": f"#/components/schemas/{input_schema_name}"
                            }
                        }
                    },
                },
                "responses": {
                    "200": {
                        "description": "Successful response",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "$ref": f"#/components/schemas/{output_schema_name}"
                                }
                            }
                        },
                    },
                    "400": {"description": "Bad request - invalid input"},
                    "500": {"description": "Internal server error"},
                },
            }
        }

        return path_spec

    def generate_openapi_spec(self) -> Dict[str, Any]:
        """Generate complete OpenAPI specification"""
        print(f"Looking for functions in: {self.functions_dir}")

        function_dirs = self.get_function_directories()

        if not function_dirs:
            print("No function directories found")
            return self.openapi_spec

        print(f"Processing {len(function_dirs)} function(s)...")

        for func_dir in function_dirs:
            print(f"Processing function: {func_dir.name}")

            # Import function components
            metadata = self.import_function_components(func_dir)

            if metadata:
                # Generate path specification
                path_spec = self.generate_path_spec(metadata)

                # Add to OpenAPI spec
                endpoint_path = f"/{metadata.name}"
                self.openapi_spec["paths"][endpoint_path] = path_spec

                print(f"✓ Successfully processed {metadata.name}")
            else:
                print(f"✗ Failed to process {func_dir.name}")

        return self.openapi_spec

    def save_specifications(self, output_dir: str = "."):
        """Save OpenAPI specifications to files"""
        output_path = Path(output_dir) / "openapi"

        if not output_path.exists():
            output_path.mkdir(parents=True)

        # Save JSON
        json_file = output_path / "openapi.json"
        with open(json_file, "w", encoding="utf-8") as f:
            json.dump(self.openapi_spec, f, indent=2, ensure_ascii=False)

        # Save YAML
        yaml_file = output_path / "openapi.yaml"
        with open(yaml_file, "w", encoding="utf-8") as f:
            yaml.dump(
                self.openapi_spec,
                f,
                default_flow_style=False,
                allow_unicode=True,
                indent=2,
            )

        print(f"OpenAPI specifications saved:")
        print(f"  JSON: {json_file}")
        print(f"  YAML: {yaml_file}")


def main():
    """Main function to generate OpenAPI specifications"""
    try:
        # Create generator instance
        generator = OpenAPIGenerator("develop_functions")

        # Generate OpenAPI specification
        spec = generator.generate_openapi_spec()

        # Save to files
        generator.save_specifications()

        print("\n✓ OpenAPI generation completed successfully!")

        # Print summary
        paths_count = len(spec.get("paths", {}))
        schemas_count = len(spec.get("components", {}).get("schemas", {}))
        print(f"Generated {paths_count} endpoint(s) with {schemas_count} schema(s)")

    except Exception as e:
        print(f"Error generating OpenAPI specification: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
