"""
Validation functions for Stash Sorter.

Provides validators for user inputs and data structures.
"""

from typing import List, Tuple, Dict, Any, Optional


class ValidationError(Exception):
    """Exception raised for validation errors."""
    pass


def validate_rating(rating: Any) -> bool:
    """
    Validate a rating value.

    Args:
        rating: Rating value to validate

    Returns:
        True if valid

    Raises:
        ValidationError: If rating is invalid

    Example:
        >>> validate_rating(80)
        True
        >>> validate_rating(150)
        ValidationError: Rating must be between 0 and 100, got: 150
    """
    # Check if it's an integer
    if not isinstance(rating, int):
        try:
            rating = int(rating)
        except (ValueError, TypeError):
            raise ValidationError(f"Rating must be an integer, got: {type(rating).__name__}")

    # Check range
    if not (0 <= rating <= 100):
        raise ValidationError(f"Rating must be between 0 and 100, got: {rating}")

    return True


def validate_sort_direction(direction: str) -> bool:
    """
    Validate a sort direction value.

    Args:
        direction: Sort direction to validate ("asc", "desc", or "random")

    Returns:
        True if valid

    Raises:
        ValidationError: If direction is invalid

    Example:
        >>> validate_sort_direction("asc")
        True
        >>> validate_sort_direction("invalid")
        ValidationError: Sort direction must be one of ['asc', 'desc', 'random'], got: invalid
    """
    valid_directions = ["asc", "desc", "random"]

    if not isinstance(direction, str):
        raise ValidationError(f"Sort direction must be a string, got: {type(direction).__name__}")

    direction_lower = direction.lower()
    if direction_lower not in valid_directions:
        raise ValidationError(
            f"Sort direction must be one of {valid_directions}, got: {direction}"
        )

    return True


def validate_scene_filter(scene_filter: Dict[str, Any]) -> bool:
    """
    Validate a scene filter structure.

    Args:
        scene_filter: Scene filter dictionary to validate

    Returns:
        True if valid

    Raises:
        ValidationError: If filter structure is invalid

    Example:
        >>> validate_scene_filter({
        ...     "rating100": {"value": 80, "modifier": "GREATER_THAN"}
        ... })
        True
    """
    if not isinstance(scene_filter, dict):
        raise ValidationError(f"Scene filter must be a dictionary, got: {type(scene_filter).__name__}")

    # Valid modifier values
    valid_modifiers = [
        "EQUALS", "NOT_EQUALS",
        "GREATER_THAN", "LESS_THAN",
        "IS_NULL", "NOT_NULL",
        "INCLUDES", "EXCLUDES",
        "INCLUDES_ALL"
    ]

    # Check each filter criterion
    for field, criterion in scene_filter.items():
        if isinstance(criterion, dict):
            # Check if modifier is present and valid
            if "modifier" in criterion:
                modifier = criterion["modifier"]
                if modifier not in valid_modifiers:
                    raise ValidationError(
                        f"Invalid modifier '{modifier}' for field '{field}'. "
                        f"Must be one of {valid_modifiers}"
                    )

            # Check if value is present for non-null modifiers
            if "modifier" in criterion and criterion["modifier"] not in ["IS_NULL", "NOT_NULL"]:
                if "value" not in criterion:
                    raise ValidationError(
                        f"Field '{field}' requires a 'value' when using modifier '{criterion['modifier']}'"
                    )

    return True


def validate_sort_keys(sort_keys: List[Tuple[str, str]], available_fields: Optional[List[str]] = None) -> bool:
    """
    Validate a list of sort keys.

    Args:
        sort_keys: List of (field, direction) tuples
        available_fields: Optional list of available field names. If provided, validates field names.

    Returns:
        True if valid

    Raises:
        ValidationError: If sort keys are invalid

    Example:
        >>> validate_sort_keys([("rating100", "desc"), ("date", "asc")])
        True
        >>> validate_sort_keys([("rating100", "desc"), ("rating100", "asc")])
        ValidationError: Duplicate sort field: rating100
    """
    if not isinstance(sort_keys, list):
        raise ValidationError(f"Sort keys must be a list, got: {type(sort_keys).__name__}")

    if len(sort_keys) == 0:
        raise ValidationError("Sort keys list cannot be empty")

    seen_fields = set()

    for i, item in enumerate(sort_keys):
        # Check tuple structure
        if not isinstance(item, (tuple, list)) or len(item) != 2:
            raise ValidationError(
                f"Sort key at index {i} must be a (field, direction) tuple, got: {item}"
            )

        field, direction = item

        # Validate field name type
        if not isinstance(field, str):
            raise ValidationError(
                f"Sort field at index {i} must be a string, got: {type(field).__name__}"
            )

        # Validate field name if available_fields is provided
        if available_fields is not None:
            if field not in available_fields:
                raise ValidationError(
                    f"Unknown sort field '{field}'. Available fields: {available_fields}"
                )

        # Validate direction
        validate_sort_direction(direction)

        # Check for duplicates
        if field in seen_fields:
            raise ValidationError(f"Duplicate sort field: {field}")

        seen_fields.add(field)

    return True


def validate_scene_id(scene_id: Any) -> bool:
    """
    Validate a scene ID.

    Args:
        scene_id: Scene ID to validate

    Returns:
        True if valid

    Raises:
        ValidationError: If scene ID is invalid

    Example:
        >>> validate_scene_id("123")
        True
        >>> validate_scene_id("")
        ValidationError: Scene ID cannot be empty
    """
    if scene_id is None:
        raise ValidationError("Scene ID cannot be None")

    # Convert to string if needed
    scene_id_str = str(scene_id)

    if not scene_id_str or scene_id_str.strip() == "":
        raise ValidationError("Scene ID cannot be empty")

    return True


def validate_group_id(group_id: Any) -> bool:
    """
    Validate a group ID.

    Args:
        group_id: Group ID to validate

    Returns:
        True if valid

    Raises:
        ValidationError: If group ID is invalid

    Example:
        >>> validate_group_id("456")
        True
        >>> validate_group_id(None)
        ValidationError: Group ID cannot be None
    """
    if group_id is None:
        raise ValidationError("Group ID cannot be None")

    # Convert to string if needed
    group_id_str = str(group_id)

    if not group_id_str or group_id_str.strip() == "":
        raise ValidationError("Group ID cannot be empty")

    return True


def validate_positive_int(value: Any, name: str = "Value") -> bool:
    """
    Validate that a value is a positive integer.

    Args:
        value: Value to validate
        name: Name of the value for error messages

    Returns:
        True if valid

    Raises:
        ValidationError: If value is invalid

    Example:
        >>> validate_positive_int(5, "scene_index")
        True
        >>> validate_positive_int(-1, "scene_index")
        ValidationError: scene_index must be non-negative, got: -1
    """
    if not isinstance(value, int):
        try:
            value = int(value)
        except (ValueError, TypeError):
            raise ValidationError(f"{name} must be an integer, got: {type(value).__name__}")

    if value < 0:
        raise ValidationError(f"{name} must be non-negative, got: {value}")

    return True


def validate_non_empty_string(value: Any, name: str = "Value") -> bool:
    """
    Validate that a value is a non-empty string.

    Args:
        value: Value to validate
        name: Name of the value for error messages

    Returns:
        True if valid

    Raises:
        ValidationError: If value is invalid

    Example:
        >>> validate_non_empty_string("Test", "group_name")
        True
        >>> validate_non_empty_string("", "group_name")
        ValidationError: group_name cannot be empty
    """
    if not isinstance(value, str):
        raise ValidationError(f"{name} must be a string, got: {type(value).__name__}")

    if not value or value.strip() == "":
        raise ValidationError(f"{name} cannot be empty")

    return True


if __name__ == "__main__":
    # Test validators
    print("Testing validators...")

    # Test validate_rating
    print("\n--- Testing validate_rating ---")
    try:
        validate_rating(80)
        print("[PASS] Valid rating: 80")
    except ValidationError as e:
        print(f"[FAIL] Error: {e}")

    try:
        validate_rating(150)
        print("[FAIL] Should have failed: 150")
    except ValidationError as e:
        print(f"[PASS] Caught error: {e}")

    # Test validate_sort_direction
    print("\n--- Testing validate_sort_direction ---")
    for direction in ["asc", "desc", "random"]:
        try:
            validate_sort_direction(direction)
            print(f"[PASS] Valid direction: {direction}")
        except ValidationError as e:
            print(f"[FAIL] Error: {e}")

    try:
        validate_sort_direction("invalid")
        print("[FAIL] Should have failed: invalid")
    except ValidationError as e:
        print(f"[PASS] Caught error: {e}")

    # Test validate_scene_filter
    print("\n--- Testing validate_scene_filter ---")
    valid_filter = {
        "rating100": {"value": 80, "modifier": "GREATER_THAN"},
        "path": {"value": "/videos/", "modifier": "INCLUDES"}
    }
    try:
        validate_scene_filter(valid_filter)
        print("[PASS] Valid scene filter")
    except ValidationError as e:
        print(f"[FAIL] Error: {e}")

    invalid_filter = {
        "rating100": {"value": 80, "modifier": "INVALID_MODIFIER"}
    }
    try:
        validate_scene_filter(invalid_filter)
        print("[FAIL] Should have failed: invalid modifier")
    except ValidationError as e:
        print(f"[PASS] Caught error: {e}")

    # Test validate_sort_keys
    print("\n--- Testing validate_sort_keys ---")
    valid_sort_keys = [("rating100", "desc"), ("date", "asc")]
    try:
        validate_sort_keys(valid_sort_keys)
        print("[PASS] Valid sort keys")
    except ValidationError as e:
        print(f"[FAIL] Error: {e}")

    duplicate_sort_keys = [("rating100", "desc"), ("rating100", "asc")]
    try:
        validate_sort_keys(duplicate_sort_keys)
        print("[FAIL] Should have failed: duplicate fields")
    except ValidationError as e:
        print(f"[PASS] Caught error: {e}")

    # Test with available_fields
    available = ["rating100", "date", "title"]
    try:
        validate_sort_keys([("invalid_field", "asc")], available_fields=available)
        print("[FAIL] Should have failed: unknown field")
    except ValidationError as e:
        print(f"[PASS] Caught error: {e}")

    print("\nValidator tests completed!")
