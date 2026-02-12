import os
import subprocess
import json
import shutil
import argparse
from urllib.parse import urlparse

# Constants
SKILLS_DIR = os.path.expanduser("~/.skill_store/skills")
REGISTRY_FILE = os.path.expanduser("~/.skill_store/registry.json")

class SkillStoreCLI:
    def __init__(self):
        self._ensure_directories()
        self.registry = self._load_registry()

    def _ensure_directories(self):
        os.makedirs(SKILLS_DIR, exist_ok=True)
        os.makedirs(os.path.dirname(REGISTRY_FILE), exist_ok=True)

    def _load_registry(self):
        if os.path.exists(REGISTRY_FILE):
            with open(REGISTRY_FILE, 'r') as f:
                return json.load(f)
        return {"skills": {}}

    def _save_registry(self):
        with open(REGISTRY_FILE, 'w') as f:
            json.dump(self.registry, f, indent=2)

    def _run_command(self, command, cwd=None, capture_output=False):
        try:
            result = subprocess.run(
                command,
                cwd=cwd,
                capture_output=capture_output,
                text=True,
                check=True
            )
            return result.stdout.strip() if capture_output else None
        except subprocess.CalledProcessError as e:
            print(f"Error executing command: {' '.join(command)}")
            print(f"Stderr: {e.stderr.strip()}")
            raise
        except FileNotFoundError:
            print(f"Error: Command not found. Is '{command[0]}' installed and in your PATH?")
            raise

    def _get_skill_name_from_url(self, github_url):
        path = urlparse(github_url).path
        # Assumes format like /owner/repo(.git)
        parts = [p for p in path.split('/') if p]
        if len(parts) >= 2:
            return parts[1].replace(".git", "")
        return None

    def search_skills(self, keyword=None, tag=None):
        print("Searching for skills (GitHub search not implemented yet)...")
        print("This feature would typically involve GitHub API search.")
        print("For now, you can manually find GitHub repos and use 'install'.")

    def install_skill(self, github_url):
        skill_name = self._get_skill_name_from_url(github_url)
        if not skill_name:
            print(f"Error: Could not determine skill name from URL: {github_url}")
            return

        skill_path = os.path.join(SKILLS_DIR, skill_name)

        if os.path.exists(skill_path):
            print(f"Skill '{skill_name}' already exists. Use 'update' to refresh.")
            return

        print(f"Installing skill '{skill_name}' from {github_url}...")
        try:
            self._run_command(["git", "clone", github_url, skill_path])
            # Validate and add to registry
            self.validate_skill(skill_name, verbose=False) # Validate silently during install
            metadata = self._get_skill_metadata(skill_name)
            self.registry["skills"][skill_name] = {
                "path": skill_path,
                "url": github_url,
                "version": self._get_git_commit_hash(skill_path),
                "metadata": metadata
            }
            self._save_registry()
            print(f"Skill '{skill_name}' installed successfully.")
        except Exception as e:
            print(f"Failed to install skill '{skill_name}': {e}")
            if os.path.exists(skill_path):
                shutil.rmtree(skill_path) # Clean up partial install

    def list_skills(self):
        if not self.registry["skills"]:
            print("No skills installed.")
            return

        print("\n--- Installed Skills ---")
        for name, data in self.registry["skills"].items():
            print(f"Name: {name}")
            print(f"  Path: {data['path']}")
            print(f"  URL: {data['url']}")
            print(f"  Version: {data.get('version', 'N/A')}")
            metadata = data.get('metadata', {})
            if metadata:
                print("  Metadata:")
                for k, v in metadata.items():
                    print(f"    {k}: {v}")
            print("-" * 30)

    def update_skill(self, skill_name):
        if skill_name not in self.registry["skills"]:
            print(f"Skill '{skill_name}' not found in registry.")
            return

        skill_data = self.registry["skills"][skill_name]
        skill_path = skill_data["path"]

        if not os.path.exists(os.path.join(skill_path, ".git")):
            print(f"Error: '{skill_name}' at '{skill_path}' is not a git repository. Cannot update.")
            return

        print(f"Updating skill '{skill_name}'...")
        try:
            self._run_command(["git", "pull"], cwd=skill_path)
            self.registry["skills"][skill_name]["version"] = self._get_git_commit_hash(skill_path)
            # Re-validate and update metadata
            self.validate_skill(skill_name, verbose=False)
            self.registry["skills"][skill_name]["metadata"] = self._get_skill_metadata(skill_name)
            self._save_registry()
            print(f"Skill '{skill_name}' updated successfully.")
        except Exception as e:
            print(f"Failed to update skill '{skill_name}': {e}")

    def remove_skill(self, skill_name):
        if skill_name not in self.registry["skills"]:
            print(f"Skill '{skill_name}' not found in registry.")
            return

        skill_path = self.registry["skills"][skill_name]["path"]

        print(f"Removing skill '{skill_name}' from {skill_path}...")
        try:
            shutil.rmtree(skill_path)
            del self.registry["skills"][skill_name]
            self._save_registry()
            print(f"Skill '{skill_name}' removed successfully.")
        except Exception as e:
            print(f"Failed to remove skill '{skill_name}': {e}")

    def validate_skill(self, skill_name, verbose=True):
        if skill_name not in self.registry["skills"]:
            print(f"Skill '{skill_name}' not found in registry.")
            return False

        skill_path = self.registry["skills"][skill_name]["path"]
        is_valid = True
        messages = []

        if verbose:
            messages.append(f"Validating skill '{skill_name}' at '{skill_path}':")

        # Check for SKILL.md
        skill_md_path = os.path.join(skill_path, "SKILL.md")
        if not os.path.exists(skill_md_path):
            is_valid = False
            messages.append(f"  - WARNING: SKILL.md not found.")
        else:
            messages.append(f"  - SKILL.md found.")

        # Check for common script files (e.g., skill.py, main.py, run.sh)
        found_scripts = []
        for script_name in ["skill.py", "main.py", "run.sh", "setup.py"]:
            if os.path.exists(os.path.join(skill_path, script_name)):
                found_scripts.append(script_name)

        if not found_scripts:
            is_valid = False
            messages.append(f"  - WARNING: No common script files (skill.py, main.py, run.sh, setup.py) found.")
        else:
            messages.append(f"  - Found script files: {', '.join(found_scripts)}")

        # Check for a skill manifest (e.g., skill.json or similar, if we decide to implement a more complex one)
        # For now, let's just check for metadata in SKILL.md (simple approach)

        if verbose:
            for msg in messages:
                print(msg)
            if is_valid:
                print(f"Skill '{skill_name}' appears to be valid.")
            else:
                print(f"Skill '{skill_name}' has validation warnings/errors.")

        return is_valid

    def _get_skill_metadata(self, skill_name):
        """
        Extracts simple metadata from SKILL.md.
        A more advanced version might parse structured metadata (e.g., YAML frontmatter).
        For now, just a placeholder.
        """
        skill_path = os.path.join(SKILLS_DIR, skill_name)
        skill_md_path = os.path.join(skill_path, "SKILL.md")
        metadata = {}
        if os.path.exists(skill_md_path):
            with open(skill_md_path, 'r') as f:
                content = f.read()
                # Simple extraction: look for "Name:", "Description:", "Tags:"
                for line in content.splitlines():
                    if line.startswith("Name:"):
                        metadata["name"] = line.split(":", 1)[1].strip()
                    elif line.startswith("Description:"):
                        metadata["description"] = line.split(":", 1)[1].strip()
                    elif line.startswith("Tags:"):
                        metadata["tags"] = [t.strip() for t in line.split(":", 1)[1].split(',')]
        return metadata

    def _get_git_commit_hash(self, repo_path):
        try:
            return self._run_command(["git", "rev-parse", "HEAD"], cwd=repo_path, capture_output=True)
        except Exception:
            return "N/A"

def main():
    parser = argparse.ArgumentParser(
        description="Skill Store CLI for discovering, installing, and managing AI agent skills."
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands", required=True)

    # Search command
    search_parser = subparsers.add_parser("search", help="Search for skills on GitHub (not fully implemented).")
    search_parser.add_argument("--keyword", help="Keyword to search for.")
    search_parser.add_argument("--tag", help="Tag to search for.")

    # Install command
    install_parser = subparsers.add_parser("install", help="Install a skill from a GitHub URL.")
    install_parser.add_argument("github_url", help="GitHub URL of the skill repository (e.g., https://github.com/owner/repo.git).")

    # List command
    list_parser = subparsers.add_parser("list", help="List installed skills.")

    # Update command
    update_parser = subparsers.add_parser("update", help="Update an installed skill.")
    update_parser.add_argument("skill_name", help="Name of the skill to update.")

    # Remove command
    remove_parser = subparsers.add_parser("remove", help="Remove an installed skill.")
    remove_parser.add_argument("skill_name", help="Name of the skill to remove.")

    # Validate command
    validate_parser = subparsers.add_parser("validate", help="Validate the structure of an installed skill.")
    validate_parser.add_argument("skill_name", help="Name of the skill to validate.")

    args = parser.parse_args()
    cli = SkillStoreCLI()

    if args.command == "search":
        cli.search_skills(args.keyword, args.tag)
    elif args.command == "install":
        cli.install_skill(args.github_url)
    elif args.command == "list":
        cli.list_skills()
    elif args.command == "update":
        cli.update_skill(args.skill_name)
    elif args.command == "remove":
        cli.remove_skill(args.skill_name)
    elif args.command == "validate":
        cli.validate_skill(args.skill_name)

if __name__ == "__main__":
    main()
