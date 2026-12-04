
from automation.remediation.registry import get_action


def validate_action(action_name, parameters):

    # 1. Check whether action is allowlisted
    action = get_action(action_name)

    if action is None:
        return False, "Action is not allowlisted"

    # 2. Parameters must be a dictionary
    if not isinstance(parameters, dict):
        return False, "Parameters must be a dictionary"

    # 3. Check required parameters
    required = action.get("required_parameters", [])

    missing = set(required) - set(parameters.keys())

    if missing:
        return False, f"Missing required parameters: {sorted(missing)}"

    # 4. Reject unexpected parameters
    unexpected = set(parameters.keys()) - set(required)

    if unexpected:
        return False, f"Unexpected parameters: {sorted(unexpected)}"

    # 5. Validate parameter types if defined in registry
    parameter_types = action.get("parameter_types", {})

    for parameter, expected_type in parameter_types.items():

        if parameter in parameters:

            value = parameters[parameter]

            # Avoid accepting bool where int is expected
            if expected_type is int and isinstance(value, bool):
                return False, f"Invalid type for parameter: {parameter}"

            if not isinstance(value, expected_type):
                return False, f"Invalid type for parameter: {parameter}"

    return True, "Action parameters validated"
