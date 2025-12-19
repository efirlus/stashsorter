#!/usr/bin/env python3
"""
Main launcher for Stash Sorter.

This script provides a menu-based interface to access all features:
1. Create sorted groups
2. Manage existing groups
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from lib.config import Config, ConfigError
from lib.logger import get_logger
from lib.ui_helpers import (
    select_from_menu, print_header, print_section,
    print_error, print_warning, print_success, print_info
)

# Import script modules
from scripts import create_sorted_group_interactive
from scripts import manage_group


logger = get_logger(__name__)


def display_main_menu() -> int:
    """
    Display the main menu and get user selection.

    Returns:
        Selected menu index (0-based), or -1 to exit
    """
    print_header("Stash Sorter - Main Menu")
    print_info("Scene group sorting and management tool for StashApp")

    menu_options = [
        "Create Sorted Group - Create new group with filters and sorting rules",
        "Manage Group - Remove scenes and re-sort existing groups",
        "Exit"
    ]

    choice = select_from_menu("Select an option", menu_options, allow_back=False)

    return choice




def main():
    """Main entry point."""
    try:
        # ASCII Art Banner
        print("\n" + "=" * 60)
        print("""
   _____ _             _       _____            _
  / ____| |           | |     / ____|          | |
 | (___ | |_ __ _ ___| |__  | (___   ___  _ __| |_ ___ _ __
  \\___ \\| __/ _` / __| '_ \\  \\___ \\ / _ \\| '__| __/ _ \\ '__|
  ____) | || (_| \\__ \\ | | | ____) | (_) | |  | ||  __/ |
 |_____/ \\__\\__,_|___/_| |_||_____/ \\___/|_|   \\__\\___|_|

        """)
        print("=" * 60)
        print_info("Scene group sorting and management tool for StashApp")
        print_info("Version: 1.0.0")
        print("=" * 60 + "\n")

        # Config validation
        try:
            config = Config()
            logger.info("Configuration loaded successfully")
            print_success(f"Stash server: {config.stash_url}")

            if config.dry_run:
                print_warning("⚠ DRY_RUN mode is enabled. No actual changes will be made.")
                print_info("To disable DRY_RUN mode, set DRY_RUN=false in .env file.\n")

        except ConfigError as e:
            print_error("Configuration error:")
            print_error(str(e))
            print_info("\nPlease check your .env file and set required configuration.")
            print_info("Required settings: STASH_URL, STASH_API_KEY")
            sys.exit(1)

        # Main loop
        while True:
            choice = display_main_menu()

            if choice == 0:
                # Create sorted group - integrated workflow
                print_section("Create Sorted Group")
                try:
                    create_sorted_group_interactive.main()
                except Exception as e:
                    print_error(f"Error occurred: {e}")
                    logger.exception("Error in create_sorted_group_interactive")

            elif choice == 1:
                # Manage group
                print_section("Manage Group")
                try:
                    manage_group.main()
                except Exception as e:
                    print_error(f"Error occurred: {e}")
                    logger.exception("Error in manage_group")

            elif choice == 2:
                # Exit
                print_success("\nExiting program. Goodbye!")
                break

            else:
                print_warning("Unknown selection.")

    except KeyboardInterrupt:
        print_warning("\n\nProgram interrupted by user.")
        sys.exit(0)
    except Exception as e:
        print_error(f"\nFatal error occurred: {e}")
        logger.exception("Fatal error in main()")
        sys.exit(1)
    finally:
        # Clean up cache files on exit
        try:
            from lib.cache_manager import clean_cache
            clean_cache()
        except Exception as e:
            logger.warning(f"Cache cleanup failed: {e}")


if __name__ == "__main__":
    main()
