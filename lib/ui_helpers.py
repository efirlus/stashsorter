"""
UI helper functions for Stash Sorter.

Provides interactive console UI utilities for user input and display.
"""

from typing import List, Optional, Dict, Any


def select_from_menu(title: str, options: List[str], allow_back: bool = True) -> int:
    """
    Display a menu and get user selection.

    Args:
        title: Menu title to display
        options: List of menu option strings
        allow_back: Whether to add a "Back" option (default: True)

    Returns:
        Index of selected option (0-based). Returns -1 if user selected "Back".

    Example:
        >>> options = ["Create new group", "Manage existing group", "Exit"]
        >>> choice = select_from_menu("Main Menu", options)
        >>> print(f"Selected: {options[choice]}")
    """
    print(f"\n{'=' * 60}")
    print(f"  {title}")
    print('=' * 60)

    # Display options
    for i, option in enumerate(options, start=1):
        print(f"  {i}. {option}")

    if allow_back:
        print(f"  0. Back / Cancel")

    print('=' * 60)

    # Get user input
    while True:
        try:
            choice = input("Select an option: ").strip()
            choice_num = int(choice)

            # Validate range
            if allow_back and choice_num == 0:
                return -1

            if 1 <= choice_num <= len(options):
                return choice_num - 1  # Return 0-based index

            print(f"Invalid choice. Please enter a number between {'0' if allow_back else '1'} and {len(options)}.")

        except ValueError:
            print("Invalid input. Please enter a number.")
        except KeyboardInterrupt:
            print("\nOperation cancelled.")
            return -1


def confirm(prompt: str, default: bool = False) -> bool:
    """
    Ask user for yes/no confirmation.

    Args:
        prompt: Confirmation prompt to display
        default: Default value if user presses Enter (default: False)

    Returns:
        True if user confirmed, False otherwise

    Example:
        >>> if confirm("Do you want to continue?", default=True):
        ...     print("Continuing...")
    """
    default_str = "Y/n" if default else "y/N"
    prompt_text = f"{prompt} [{default_str}]: "

    while True:
        try:
            response = input(prompt_text).strip().lower()

            if not response:
                return default

            if response in ('y', 'yes'):
                return True
            elif response in ('n', 'no'):
                return False
            else:
                print("Please enter 'y' or 'n'.")

        except KeyboardInterrupt:
            print("\nOperation cancelled.")
            return False


def input_text(prompt: str, default: str = "") -> str:
    """
    Get text input from user.

    Args:
        prompt: Input prompt to display
        default: Default value if user presses Enter (default: "")

    Returns:
        User input string

    Example:
        >>> name = input_text("Enter group name", default="New Group")
        >>> print(f"Group name: {name}")
    """
    if default:
        prompt_text = f"{prompt} [{default}]: "
    else:
        prompt_text = f"{prompt}: "

    try:
        response = input(prompt_text).strip()
        return response if response else default
    except KeyboardInterrupt:
        print("\nOperation cancelled.")
        return default


def input_number(
    prompt: str,
    min_val: Optional[int] = None,
    max_val: Optional[int] = None,
    default: Optional[int] = None
) -> Optional[int]:
    """
    Get numeric input from user with validation.

    Args:
        prompt: Input prompt to display
        min_val: Minimum allowed value (inclusive)
        max_val: Maximum allowed value (inclusive)
        default: Default value if user presses Enter

    Returns:
        Integer value, or None if cancelled

    Example:
        >>> rating = input_number("Enter rating (0-100)", min_val=0, max_val=100)
        >>> print(f"Rating: {rating}")
    """
    # Build prompt with range info
    range_info = []
    if min_val is not None and max_val is not None:
        range_info.append(f"{min_val}-{max_val}")
    elif min_val is not None:
        range_info.append(f">= {min_val}")
    elif max_val is not None:
        range_info.append(f"<= {max_val}")

    if default is not None:
        if range_info:
            prompt_text = f"{prompt} ({', '.join(range_info)}) [{default}]: "
        else:
            prompt_text = f"{prompt} [{default}]: "
    else:
        if range_info:
            prompt_text = f"{prompt} ({', '.join(range_info)}): "
        else:
            prompt_text = f"{prompt}: "

    while True:
        try:
            response = input(prompt_text).strip()

            # Handle default
            if not response:
                if default is not None:
                    return default
                else:
                    print("Please enter a number.")
                    continue

            # Parse number
            num = int(response)

            # Validate range
            if min_val is not None and num < min_val:
                print(f"Number must be at least {min_val}.")
                continue

            if max_val is not None and num > max_val:
                print(f"Number must be at most {max_val}.")
                continue

            return num

        except ValueError:
            print("Invalid input. Please enter a number.")
        except KeyboardInterrupt:
            print("\nOperation cancelled.")
            return None


def display_summary(title: str, items: Dict[str, Any]):
    """
    Display a summary of key-value pairs.

    Args:
        title: Summary title
        items: Dictionary of key-value pairs to display

    Example:
        >>> display_summary("Configuration", {
        ...     "Group Name": "High Rated",
        ...     "Sort By": "rating100 (desc)",
        ...     "Filter": "rating >= 80"
        ... })
    """
    print(f"\n{'=' * 60}")
    print(f"  {title}")
    print('=' * 60)

    for key, value in items.items():
        print(f"  {key}: {value}")

    print('=' * 60)


def display_progress(current: int, total: int, message: str = ""):
    """
    Display progress indicator.

    Args:
        current: Current progress count
        total: Total count
        message: Optional message to display

    Example:
        >>> for i in range(1, 101):
        ...     display_progress(i, 100, f"Processing scene {i}")
    """
    progress_str = f"[{current}/{total}]"

    if message:
        print(f"{progress_str} {message}")
    else:
        print(progress_str)


def print_header(text: str):
    """
    Print a formatted header.

    Args:
        text: Header text

    Example:
        >>> print_header("Starting Process")
    """
    print(f"\n{'=' * 60}")
    print(f"  {text}")
    print('=' * 60)


def print_section(text: str):
    """
    Print a formatted section divider.

    Args:
        text: Section text

    Example:
        >>> print_section("Phase 1: Data Collection")
    """
    print(f"\n--- {text} ---")


def print_error(text: str):
    """
    Print an error message.

    Args:
        text: Error message

    Example:
        >>> print_error("Failed to connect to server")
    """
    print(f"[ERROR] {text}")


def print_warning(text: str):
    """
    Print a warning message.

    Args:
        text: Warning message

    Example:
        >>> print_warning("This operation cannot be undone")
    """
    print(f"[WARNING] {text}")


def print_success(text: str):
    """
    Print a success message.

    Args:
        text: Success message

    Example:
        >>> print_success("Group created successfully")
    """
    print(f"[SUCCESS] {text}")


def print_info(text: str):
    """
    Print an info message.

    Args:
        text: Info message

    Example:
        >>> print_info("Found 42 scenes matching criteria")
    """
    print(f"[INFO] {text}")


def display_table(headers: List[str], rows: List[List[Any]], max_width: int = 20):
    """
    Display data in a simple table format.

    Args:
        headers: List of column headers
        rows: List of rows (each row is a list of values)
        max_width: Maximum width for each column (default: 20)

    Example:
        >>> headers = ["ID", "Title", "Rating"]
        >>> rows = [
        ...     ["1", "Scene A", "85"],
        ...     ["2", "Scene B", "92"]
        ... ]
        >>> display_table(headers, rows)
    """
    def truncate(text: str, width: int) -> str:
        """Truncate text to fit width."""
        text_str = str(text)
        if len(text_str) > width:
            return text_str[:width-3] + "..."
        return text_str

    # Calculate column widths
    col_widths = [min(len(h), max_width) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            if i < len(col_widths):
                col_widths[i] = max(col_widths[i], min(len(str(cell)), max_width))

    # Print headers
    header_row = " | ".join(
        truncate(h, col_widths[i]).ljust(col_widths[i])
        for i, h in enumerate(headers)
    )
    print(f"\n{header_row}")
    print("-" * len(header_row))

    # Print rows
    for row in rows:
        row_str = " | ".join(
            truncate(cell, col_widths[i]).ljust(col_widths[i])
            for i, cell in enumerate(row)
        )
        print(row_str)

    print()


if __name__ == "__main__":
    # Test UI helpers
    print("Testing UI helpers...")

    # Test print functions
    print_header("Test Header")
    print_section("Test Section")
    print_info("This is an info message")
    print_success("This is a success message")
    print_warning("This is a warning message")
    print_error("This is an error message")

    # Test display_summary
    display_summary("Test Summary", {
        "Name": "Test Group",
        "Sort": "rating100 (desc)",
        "Count": 42
    })

    # Test display_table
    print("\n--- Table Display Test ---")
    headers = ["ID", "Title", "Rating"]
    rows = [
        ["1", "Scene A", "85"],
        ["2", "Scene B with a very long title that should be truncated", "92"],
        ["3", "Scene C", "78"]
    ]
    display_table(headers, rows)

    # Test display_progress
    print("\n--- Progress Display Test ---")
    for i in range(1, 6):
        display_progress(i, 5, f"Processing item {i}")

    # Interactive tests (commented out to avoid blocking)
    # Uncomment these to test interactively
    """
    # Test select_from_menu
    choice = select_from_menu("Test Menu", ["Option 1", "Option 2", "Option 3"])
    print(f"You selected: {choice}")

    # Test confirm
    result = confirm("Do you want to continue?", default=True)
    print(f"Confirmed: {result}")

    # Test input_text
    name = input_text("Enter your name", default="John")
    print(f"Name: {name}")

    # Test input_number
    age = input_number("Enter your age", min_val=0, max_val=150, default=25)
    print(f"Age: {age}")
    """

    print("\nUI helper tests completed!")
