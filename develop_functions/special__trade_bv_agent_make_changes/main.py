import json
from copy import deepcopy
from typing import Any, List

from schemas import (
    InputDataSchema,
    OutputDataSchema,
    Case,
    Persona,
    EvaluationPrompt,
    FinalEvaluationPrompt,
    Operation,
)


def apply_operation_to_entity(
    entity: Any, operation: Operation
) -> tuple[Any, str | None]:
    """Apply a single operation to an entity and return modified entity and error if any"""
    try:
        if operation.operation == "replace":
            if hasattr(entity, operation.field):
                setattr(entity, operation.field, operation.new_value)
                return entity, None
            else:
                return entity, f"Field '{operation.field}' not found in entity"

        elif operation.operation == "add":
            # For add operations, we set the field regardless if it exists
            setattr(entity, operation.field, operation.new_value)
            return entity, None

        elif operation.operation == "remove":
            if hasattr(entity, operation.field):
                # For remove, we set to None or default value
                setattr(entity, operation.field, None)
                return entity, None
            else:
                return (
                    entity,
                    f"Field '{operation.field}' not found in entity for removal",
                )

        else:
            return entity, f"Unknown operation type: {operation.operation}"

    except Exception as e:
        return entity, f"Error applying operation: {str(e)}"


def find_entity_by_id(entities: List[Any], entity_id: int) -> tuple[Any, int]:
    """Find entity by ID and return entity and its index"""
    for i, entity in enumerate(entities):
        if entity.id == entity_id:
            return entity, i
    return None, -1


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Apply operations to entities and return modified entities"""

    # Make deep copies to avoid modifying original data
    cases_list = deepcopy(data.cases_list)
    personas_list = deepcopy(data.personas_list)
    evaluation_prompts_list = deepcopy(data.evaluation_prompts_list)
    final_evaluation_prompts_list = deepcopy(data.final_evaluation_prompts_list)

    applied_count = 0
    errors = []

    # Process each operation
    for operation in data.operations:
        try:
            entity_lists = {
                "case": cases_list,
                "persona": personas_list,
                "evaluation_prompt": evaluation_prompts_list,
                "final_evaluation_prompt": final_evaluation_prompts_list,
            }

            if operation.entity not in entity_lists:
                errors.append(f"Unknown entity type: {operation.entity}")
                continue

            target_list = entity_lists[operation.entity]
            entity, entity_index = find_entity_by_id(target_list, operation.entity_id)

            if entity is None:
                errors.append(
                    f"Entity with ID {operation.entity_id} not found in {operation.entity}"
                )
                continue

            # Apply the operation
            modified_entity, error = apply_operation_to_entity(entity, operation)

            if error:
                errors.append(
                    f"Operation failed for {operation.entity} ID {operation.entity_id}: {error}"
                )
                continue

            # Update the entity in the list
            target_list[entity_index] = modified_entity
            applied_count += 1

        except Exception as e:
            errors.append(f"Unexpected error processing operation: {str(e)}")

    return OutputDataSchema(
        cases_list=cases_list,
        personas_list=personas_list,
        evaluation_prompts_list=evaluation_prompts_list,
        final_evaluation_prompts_list=final_evaluation_prompts_list,
        applied_operations_count=applied_count,
        errors=errors,
    )


if __name__ == "__main__":
    import asyncio

    # Example test data
    sample_operations = [
        Operation(
            operation="replace",
            entity="case",
            entity_id=1,
            field="title",
            old_value="Coffee Supplier Negotiations",
            new_value="Advanced Coffee Supplier Negotiations",
        ),
        Operation(
            operation="replace",
            entity="persona",
            entity_id=1,
            field="name",
            old_value="Miguel",
            new_value="Miguel Rodriguez",
        ),
    ]

    with open("test_data.json", "r") as f:
        test_data = json.load(f)
        # Convert to new format
        sample_data = InputDataSchema(
            cases_list=[Case(**case) for case in test_data.get("cases_list", [])],
            personas_list=[
                Persona(**persona) for persona in test_data.get("personas_list", [])
            ],
            evaluation_prompts_list=[
                EvaluationPrompt(**ep)
                for ep in test_data.get("evaluation_prompts_list", [])
            ],
            final_evaluation_prompts_list=[
                FinalEvaluationPrompt(**fep)
                for fep in test_data.get("final_evaluation_prompts_list", [])
            ],
            operations=sample_operations,
        )

    result = asyncio.run(main_func(sample_data))
    print(f"Applied {result.applied_operations_count} operations")
    if result.errors:
        print(f"Errors: {result.errors}")
    print(f"Modified case title: {result.cases_list[0].title}")
    print(f"Modified persona name: {result.personas_list[0].name}")
