"""
StashApp GraphQL client for Stash Sorter.

Provides a client class to interact with the StashApp GraphQL API.
"""

import time
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

import requests
from typing import Dict, Any, Optional
from lib.logger import get_logger


class GraphQLError(Exception):
    """Exception raised for GraphQL API errors."""
    pass


class StashClient:
    """
    Client for interacting with StashApp GraphQL API.

    Handles authentication, request execution, error handling, and retry logic.
    """

    def __init__(self, url: str, api_key: str, timeout: int = 30, max_retries: int = 3, dry_run: bool = False):
        """
        Initialize StashApp GraphQL client.

        Args:
            url: GraphQL endpoint URL
            api_key: API key for authentication
            timeout: Request timeout in seconds (default: 30)
            max_retries: Maximum number of retry attempts (default: 3)
            dry_run: If True, mutations will be logged but not executed (default: False)
        """
        self.url = url
        self.api_key = api_key
        self.timeout = timeout
        self.max_retries = max_retries
        self.dry_run = dry_run

        # Initialize logger
        self.logger = get_logger("stash_client")

        # Create requests session
        self.session = requests.Session()

        # Set headers
        self.session.headers.update({
            "ApiKey": api_key,
            "Content-Type": "application/json",
            "Accept": "application/json"
        })

        self.logger.info(f"StashClient initialized (url={url}, dry_run={dry_run})")

    def query(self, query_string: str, variables: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Execute a GraphQL query or mutation.

        Args:
            query_string: GraphQL query/mutation string
            variables: Optional variables dictionary

        Returns:
            GraphQL response data

        Raises:
            GraphQLError: If the GraphQL API returns errors
            requests.exceptions.RequestException: If the HTTP request fails

        Example:
            >>> client = StashClient(url, api_key)
            >>> query = "query { findScenes { count } }"
            >>> result = client.query(query)
            >>> print(result['findScenes']['count'])
        """
        # Build payload
        payload = {
            "query": query_string
        }
        if variables:
            payload["variables"] = variables

        # Log the request
        self.logger.debug(f"Executing GraphQL request: {query_string[:100]}...")
        if variables:
            self.logger.debug(f"Variables: {variables}")

        try:
            # Execute request with retry logic
            response = self._execute_with_retry(payload)

            # Parse JSON response
            try:
                data = response.json()
            except ValueError as e:
                self.logger.error(f"Failed to parse JSON response: {e}")
                self.logger.error(f"Response text: {response.text[:500]}")
                raise GraphQLError(f"Invalid JSON response from server: {e}")

            # Check for GraphQL errors
            if "errors" in data:
                errors = data["errors"]
                error_messages = [err.get("message", str(err)) for err in errors]
                error_str = "; ".join(error_messages)
                self.logger.error(f"GraphQL errors: {error_str}")
                raise GraphQLError(f"GraphQL query failed: {error_str}")

            # Return data
            if "data" not in data:
                self.logger.error(f"No 'data' field in response: {data}")
                raise GraphQLError("Response missing 'data' field")

            return data["data"]

        except requests.exceptions.Timeout as e:
            self.logger.error(f"Request timeout after {self.timeout}s: {e}")
            raise
        except requests.exceptions.ConnectionError as e:
            self.logger.error(f"Connection error: {e}")
            raise
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Request failed: {e}")
            raise

    def _execute_with_retry(self, payload: Dict[str, Any]) -> requests.Response:
        """
        Execute HTTP request with exponential backoff retry logic.

        Args:
            payload: Request payload

        Returns:
            Response object

        Raises:
            requests.exceptions.RequestException: If all retries fail
        """
        last_exception = None

        for attempt in range(self.max_retries):
            try:
                response = self.session.post(
                    self.url,
                    json=payload,
                    timeout=self.timeout
                )

                # Check HTTP status
                if response.status_code != 200:
                    self.logger.error(f"HTTP {response.status_code}: {response.text[:500]}")
                response.raise_for_status()

                return response

            except requests.exceptions.Timeout as e:
                last_exception = e
                if attempt < self.max_retries - 1:
                    wait_time = 2 ** attempt  # Exponential backoff: 1s, 2s, 4s
                    self.logger.warning(
                        f"Request timeout (attempt {attempt + 1}/{self.max_retries}). "
                        f"Retrying in {wait_time}s..."
                    )
                    time.sleep(wait_time)
                else:
                    self.logger.error(f"All {self.max_retries} retry attempts failed")
                    raise

            except requests.exceptions.RequestException as e:
                # Don't retry on non-timeout errors
                self.logger.error(f"Request failed: {e}")
                raise

        # This should never be reached, but just in case
        if last_exception:
            raise last_exception
        raise requests.exceptions.RequestException("Request failed after retries")

    def _is_mutation(self, query_string: str) -> bool:
        """
        Check if a GraphQL query is a mutation.

        Args:
            query_string: GraphQL query string

        Returns:
            True if the query is a mutation
        """
        return query_string.strip().startswith("mutation")

    def __repr__(self) -> str:
        """Return a string representation of the client."""
        return (
            f"StashClient("
            f"url={self.url!r}, "
            f"dry_run={self.dry_run}, "
            f"timeout={self.timeout})"
        )

    # ==================== Scene Methods ====================

    def find_scenes(
        self,
        scene_filter: Optional[Dict[str, Any]] = None,
        page: int = 1,
        per_page: int = -1,
        sort: Optional[str] = None,
        direction: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Find scenes matching the given filter criteria.

        Args:
            scene_filter: Optional scene filter dictionary
            page: Page number (default: 1)
            per_page: Number of results per page, -1 for all (default: -1)
            sort: Sort field name (default: None)
            direction: Sort direction "ASC" or "DESC" (default: None)

        Returns:
            Dictionary containing:
                - count: Total number of matching scenes
                - scenes: List of scene objects

        Example:
            >>> filter = {"rating100": {"value": 80, "modifier": "GREATER_THAN"}}
            >>> result = client.find_scenes(scene_filter=filter, sort="rating100", direction="DESC")
            >>> print(f"Found {result['count']} scenes")
        """
        query = """
        query FindScenes($scene_filter: SceneFilterType, $filter: FindFilterType) {
            findScenes(scene_filter: $scene_filter, filter: $filter) {
                count
                scenes {
                    id
                    title
                    date
                    rating100
                    play_count
                    play_duration
                    last_played_at
                    organized
                    o_counter
                    files {
                        id
                        path
                        basename
                        size
                        duration
                        video_codec
                        width
                        height
                        frame_rate
                        bit_rate
                    }
                    studio {
                        id
                        name
                    }
                    performers {
                        id
                        name
                    }
                    tags {
                        id
                        name
                    }
                    groups {
                        group {
                            id
                            name
                        }
                        scene_index
                    }
                }
            }
        }
        """

        variables = {
            "scene_filter": scene_filter or {},
            "filter": {
                "page": page,
                "per_page": per_page
            }
        }

        if sort:
            variables["filter"]["sort"] = sort
        if direction:
            variables["filter"]["direction"] = direction

        self.logger.info(f"Finding scenes (filter={scene_filter}, sort={sort}, direction={direction})")
        result = self.query(query, variables)

        scenes_data = result["findScenes"]
        self.logger.info(f"Found {scenes_data['count']} scenes")

        # Post-process: add parent_folder info extracted from path
        # This is a workaround for older Stash versions that don't support parent_folder field
        for scene in scenes_data.get("scenes", []):
            for file_obj in scene.get("files", []):
                if "path" in file_obj:
                    import os
                    path = file_obj["path"]
                    parent_path = os.path.dirname(path)

                    # Add parent_folder structure
                    file_obj["parent_folder"] = {
                        "path": parent_path
                    }

        return scenes_data

    def get_scene(self, scene_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a single scene by ID.

        Args:
            scene_id: Scene ID

        Returns:
            Scene object dictionary, or None if not found

        Example:
            >>> scene = client.get_scene("123")
            >>> print(scene['title'])
        """
        query = """
        query FindScene($id: ID!) {
            findScene(id: $id) {
                id
                title
                date
                details
                url
                urls
                rating100
                play_count
                play_duration
                last_played_at
                resume_time
                organized
                o_counter
                created_at
                updated_at
                files {
                    id
                    path
                    size
                    duration
                    video_codec
                    audio_codec
                    width
                    height
                    frame_rate
                    bit_rate
                }
                studio {
                    id
                    name
                }
                performers {
                    id
                    name
                }
                tags {
                    id
                    name
                }
                groups {
                    group {
                        id
                        name
                    }
                    scene_index
                }
            }
        }
        """

        variables = {"id": scene_id}

        self.logger.debug(f"Getting scene {scene_id}")
        result = self.query(query, variables)

        return result.get("findScene")

    # ==================== Group Methods ====================

    def create_group(self, name: str, synopsis: Optional[str] = None) -> Optional[str]:
        """
        Create a new group.

        Args:
            name: Group name (required)
            synopsis: Group description/synopsis (optional)

        Returns:
            Created group ID, or None in DRY_RUN mode

        Example:
            >>> group_id = client.create_group("Best of 2024", "Top rated scenes from 2024")
            >>> print(f"Created group: {group_id}")
        """
        if self.dry_run:
            self.logger.info(f"[DRY_RUN] Would create group: {name}")
            return "dry_run_group_id"

        mutation = """
        mutation GroupCreate($input: GroupCreateInput!) {
            groupCreate(input: $input) {
                id
                name
                synopsis
                created_at
            }
        }
        """

        variables = {
            "input": {
                "name": name
            }
        }

        if synopsis:
            variables["input"]["synopsis"] = synopsis

        self.logger.info(f"Creating group: {name}")
        result = self.query(mutation, variables)

        group = result.get("groupCreate")
        if group:
            self.logger.info(f"Created group {group['id']}: {group['name']}")
            return group["id"]

        return None

    def get_group(self, group_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a group by ID.

        Args:
            group_id: Group ID

        Returns:
            Group object dictionary, or None if not found

        Example:
            >>> group = client.get_group("123")
            >>> print(group['name'])
        """
        query = """
        query FindGroup($id: ID!) {
            findGroup(id: $id) {
                id
                name
                aliases
                synopsis
                date
                rating100
                duration
                scene_count
                created_at
                updated_at
                studio {
                    id
                    name
                }
                tags {
                    id
                    name
                }
            }
        }
        """

        variables = {"id": group_id}

        self.logger.debug(f"Getting group {group_id}")
        result = self.query(query, variables)

        return result.get("findGroup")

    def get_group_scenes(self, group_id: str) -> list:
        """
        Get all scenes in a group.

        Args:
            group_id: Group ID

        Returns:
            List of scene objects in the group

        Example:
            >>> scenes = client.get_group_scenes("123")
            >>> print(f"Group has {len(scenes)} scenes")
        """
        query = """
        query FindGroup($id: ID!) {
            findGroup(id: $id) {
                id
                name
                scenes {
                    id
                    title
                    date
                    rating100
                    play_count
                    organized
                    groups {
                        group {
                            id
                            name
                        }
                        scene_index
                    }
                }
            }
        }
        """

        variables = {"id": group_id}

        self.logger.debug(f"Getting scenes for group {group_id}")
        result = self.query(query, variables)

        group = result.get("findGroup")
        if group:
            return group.get("scenes", [])

        return []

    def add_scene_to_group(
        self,
        scene_id: str,
        group_id: str,
        scene_index: Optional[int] = None
    ) -> bool:
        """
        Add a scene to a group.

        IMPORTANT: This replaces the scene's entire groups list.
        To preserve existing groups, you must include them in the mutation.

        Args:
            scene_id: Scene ID
            group_id: Group ID
            scene_index: Position in group (optional, defaults to end)

        Returns:
            True if successful

        Example:
            >>> client.add_scene_to_group("456", "123", scene_index=0)
        """
        if self.dry_run:
            self.logger.info(f"[DRY_RUN] Would add scene {scene_id} to group {group_id} at index {scene_index}")
            return True

        # First, get the scene to preserve existing groups
        scene = self.get_scene(scene_id)
        if not scene:
            self.logger.error(f"Scene {scene_id} not found")
            return False

        # Build groups list (existing + new)
        groups_input = []

        # Add existing groups
        for scene_group in scene.get("groups", []):
            groups_input.append({
                "group_id": scene_group["group"]["id"],
                "scene_index": scene_group.get("scene_index")
            })

        # Add new group
        new_group = {"group_id": group_id}
        if scene_index is not None:
            new_group["scene_index"] = scene_index

        groups_input.append(new_group)

        # Update scene
        mutation = """
        mutation SceneUpdate($input: SceneUpdateInput!) {
            sceneUpdate(input: $input) {
                id
                groups {
                    group {
                        id
                        name
                    }
                    scene_index
                }
            }
        }
        """

        variables = {
            "input": {
                "id": scene_id,
                "groups": groups_input
            }
        }

        self.logger.info(f"Adding scene {scene_id} to group {group_id}")
        result = self.query(mutation, variables)

        return result.get("sceneUpdate") is not None

    def remove_scene_from_group(self, scene_id: str, group_id: str) -> bool:
        """
        Remove a scene from a group.

        Args:
            scene_id: Scene ID
            group_id: Group ID to remove from

        Returns:
            True if successful

        Example:
            >>> client.remove_scene_from_group("456", "123")
        """
        if self.dry_run:
            self.logger.info(f"[DRY_RUN] Would remove scene {scene_id} from group {group_id}")
            return True

        # First, get the scene to get existing groups
        scene = self.get_scene(scene_id)
        if not scene:
            self.logger.error(f"Scene {scene_id} not found")
            return False

        # Build groups list excluding the target group
        groups_input = []
        for scene_group in scene.get("groups", []):
            if scene_group["group"]["id"] != group_id:
                groups_input.append({
                    "group_id": scene_group["group"]["id"],
                    "scene_index": scene_group.get("scene_index")
                })

        # Update scene
        mutation = """
        mutation SceneUpdate($input: SceneUpdateInput!) {
            sceneUpdate(input: $input) {
                id
                groups {
                    group {
                        id
                        name
                    }
                    scene_index
                }
            }
        }
        """

        variables = {
            "input": {
                "id": scene_id,
                "groups": groups_input
            }
        }

        self.logger.info(f"Removing scene {scene_id} from group {group_id}")
        result = self.query(mutation, variables)

        return result.get("sceneUpdate") is not None


if __name__ == "__main__":
    # Test StashClient
    from lib.config import get_config

    print("Testing StashClient...")

    try:
        # Load config
        config = get_config()

        # Create client
        client = StashClient(
            url=config.stash_url,
            api_key=config.stash_api_key,
            timeout=config.timeout,
            max_retries=config.max_retries,
            dry_run=config.dry_run
        )

        print(f"Client created: {client}")

        # Test simple query - get version
        version_query = """
        query {
            version {
                version
                build_time
            }
        }
        """

        print("\nExecuting version query...")
        result = client.query(version_query)
        print(f"Stash version: {result['version']['version']}")
        print(f"Build time: {result['version']['build_time']}")

        # Test find_scenes
        print("\n--- Testing find_scenes ---")
        scenes_result = client.find_scenes(per_page=5)
        print(f"Total scenes: {scenes_result['count']}")
        print(f"Retrieved: {len(scenes_result['scenes'])} scenes")
        if scenes_result['scenes']:
            first_scene = scenes_result['scenes'][0]
            print(f"First scene: {first_scene['id']} - {first_scene.get('title', 'Untitled')}")

            # Test get_scene
            print(f"\n--- Testing get_scene ---")
            scene = client.get_scene(first_scene['id'])
            if scene:
                print(f"Scene ID: {scene['id']}")
                print(f"Title: {scene.get('title', 'Untitled')}")
                print(f"Rating: {scene.get('rating100', 'N/A')}")
                print(f"Play count: {scene.get('play_count', 0)}")

        # Test group methods (DRY_RUN mode only to avoid creating real groups)
        print("\n--- Testing Group Methods (DRY_RUN) ---")

        # Enable DRY_RUN for group tests
        original_dry_run = client.dry_run
        client.dry_run = True

        # Test create_group
        group_id = client.create_group("Test Group", "This is a test group")
        print(f"Created group (dry run): {group_id}")

        # Test add_scene_to_group
        if scenes_result['scenes']:
            test_scene_id = scenes_result['scenes'][0]['id']
            success = client.add_scene_to_group(test_scene_id, "test_group_id", scene_index=0)
            print(f"Add scene to group (dry run): {success}")

            # Test remove_scene_from_group
            success = client.remove_scene_from_group(test_scene_id, "test_group_id")
            print(f"Remove scene from group (dry run): {success}")

        # Restore original dry_run setting
        client.dry_run = original_dry_run

        print("\nStashClient test completed successfully!")

    except Exception as e:
        print(f"Error during test: {e}")
        import traceback
        traceback.print_exc()
