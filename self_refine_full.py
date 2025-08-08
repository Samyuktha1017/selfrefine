import yaml
import json
import copy
from typing import Dict, Any, Tuple
from jsonschema import validate, ValidationError

# Default file paths
INPUT_FILE = "input_selfrefine.yaml"
OUTPUT_FILE = "output_selfrefine.yaml"
TRACE_FILE = "trace_log.json"

# Optional JSON schema for DSL/SARVAS structure validation
DSL_SCHEMA = {
    "type": "object",
    "properties": {
        "name": {"type": "string"},
        "description": {"type": "string"},
        "priority": {"type": "number"},
        "steps": {
            "type": "array",
            "items": {"type": "string"}
        }
    },
    "required": ["name", "description"]
}


def validate_structure(structure: Dict[str, Any], schema: Dict[str, Any]) -> bool:
    try:
        validate(instance=structure, schema=schema)
        return True
    except ValidationError as e:
        print(f"Validation Error: {e.message}")
        return False


def apply_mutation(value, error, feedback):
    if isinstance(value, str):
        return feedback if feedback and isinstance(feedback, str) else value + "_refined"
    elif isinstance(value, (int, float)):
        return value + (error * 0.1)
    elif isinstance(value, list):
        return feedback if feedback and isinstance(feedback, list) else value[:-1]
    elif isinstance(value, dict):
        return {
            k: apply_mutation(v, error, feedback.get(k) if isinstance(feedback, dict) else None)
            for k, v in value.items()
        }
    return value


def recursive_self_refine(
    structure: Dict[str, Any],
    error_gradient: Dict[str, Any],
    feedback: Dict[str, Any],
    threshold: float = 0.2
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    updated = copy.deepcopy(structure)
    delta_log = {}

    for key, value in structure.items():
        error = error_gradient.get(key, 0)
        fb = feedback.get(key, None)

        if isinstance(value, dict):
            refined_sub, trace_sub = recursive_self_refine(value, error_gradient.get(key, {}), fb or {})
            updated[key] = refined_sub
            if trace_sub:
                delta_log[key] = trace_sub
        elif error > threshold or (fb and fb != value):
            new_value = apply_mutation(value, error, fb)
            updated[key] = new_value
            delta_log[key] = {
                "old": value,
                "new": new_value,
                "error": error,
                "feedback": fb
            }

    return updated, delta_log


# def run_self_refine_static():
#     # Step 1: Load input YAML
#     with open(INPUT_FILE, 'r') as f:
#         data = yaml.safe_load(f)

#     legacy_structure = data.get("LegacyStructure", {})
#     error_gradient = data.get("ErrorGradient", {})
#     agent_feedback = data.get("AgentFeedback", {})

#     # Step 2: Validate input
#     if not validate_structure(legacy_structure, DSL_SCHEMA):
#         print("Input structure invalid. Aborting.")
#         return

#     # Step 3: Apply refinement
#     updated_structure, trace_delta = recursive_self_refine(legacy_structure, error_gradient, agent_feedback)

#     # Step 4: Save output YAML
#     output_data = {
#         "UpdatedStructure": updated_structure,
#         "SARVASTraceDelta": trace_delta
#     }

#     with open(OUTPUT_FILE, 'w') as f:
#         yaml.dump(output_data, f, sort_keys=False)

#     # Step 5: Save trace log
#     with open(TRACE_FILE, 'w') as f:
#         json.dump(trace_delta, f, indent=2)

#     print(f"Refinement complete.\n→ Output YAML: {OUTPUT_FILE}\n→ Trace Log: {TRACE_FILE}")


# if __name__ == "__main__":
#     run_self_refine_static()
