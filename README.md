# Skill Store CLI

A command-line interface for discovering, installing, and managing AI agent skills/plugins from GitHub.

## Features

1.  **Search**: (Planned) Search GitHub for agent skills by keyword/tag.
2.  **Install**: Install skills from GitHub URLs to your local skill directory.
3.  **List**: List all locally installed skills with their metadata.
4.  **Update**: Update installed skills to their latest version from GitHub (git pull).
5.  **Remove**: Uninstall skills by deleting their local repository.
6.  **Validate**: Check the structure of installed skills (e.g., presence of `SKILL.md`).
7.  **Skill Registry**: Maintains a local JSON index of installed skills.

## Installation

1.  **Clone this repository**:
    ```bash
    git clone https://github.com/leiMizzou/skill-store-cli.git
    cd skill-store-cli
    ```
2.  **Ensure Git is installed**: The CLI uses `git` internally for cloning and pulling repositories.
3.  **Run directly**:
    ```bash
    python skill_store.py --help
    ```

## Usage

The CLI operates via subcommands: `search`, `install`, `list`, `update`, `remove`, `validate`.

```bash
python skill_store.py [command] [options]
```

### Commands

*   **`search [--keyword KEYWORD] [--tag TAG]`**
    Searches for skills. Currently a placeholder.

    Example:
    ```bash
    python skill_store.py search --keyword "chatbot"
    ```

*   **`install <github_url>`**
    Installs a skill from a given GitHub repository URL. The skill will be cloned into `~/.skill_store/skills/`.

    Example:
    ```bash
    python skill_store.py install https://github.com/someuser/awesome-agent-skill.git
    ```

*   **`list`**
    Lists all skills currently installed in your local skill store.

    Example:
    ```bash
    python skill_store.py list
    ```

*   **`update <skill_name>`**
    Updates an installed skill by performing a `git pull` operation within its directory.

    Example:
    ```bash
    python skill_store.py update awesome-agent-skill
    ```

*   **`remove <skill_name>`**
    Removes an installed skill and its local directory.

    Example:
    ```bash
    python skill_store.py remove awesome-agent-skill
    ```

*   **`validate <skill_name>`**
    Validates the structure of an installed skill, checking for required files like `SKILL.md` and common script files.

    Example:
    ```bash
    python skill_store.py validate awesome-agent-skill
    ```

## Skill Structure (Conventions)

For a skill to be considered well-structured by this CLI, it is recommended to have:

*   `SKILL.md`: A markdown file describing the skill, its purpose, usage, and any metadata (e.g., Name, Description, Tags).
*   One or more executable scripts: e.g., `skill.py`, `main.py`, `run.sh`, `setup.py`.

## Configuration

Skills are installed into `~/.skill_store/skills/`.
The skill registry is stored in `~/.skill_store/registry.json`.

## Contributing

Feel free to fork the repository, make improvements, and submit pull requests.

## License

This project is licensed under the MIT License - see the `LICENSE` file for details.
