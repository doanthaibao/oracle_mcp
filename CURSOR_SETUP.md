# Connecting Oracle MCP Server to Cursor

This guide explains how to configure Cursor IDE to connect to the Oracle MCP server running in Docker.

## Prerequisites

1. Docker container is running:
   ```bash
   docker-compose up -d
   ```

2. Verify the container is running:
   ```bash
   docker-compose ps
   ```

## Configuration Steps

### Option 1: Using Docker Exec (Recommended)

This method connects Cursor directly to the running Docker container.

1. **Open Cursor Settings:**
   - Press `Ctrl+,` (or `Cmd+,` on Mac) to open Settings
   - Or go to `File > Preferences > Settings`

2. **Navigate to MCP Settings:**
   - Search for "MCP" in the settings search bar
   - Or manually navigate to the MCP configuration section

3. **Add MCP Server Configuration:**
   
   Cursor's MCP configuration is typically stored in:
   - **Linux/WSL2:** `~/.config/Cursor/User/globalStorage/mcp.json` or in workspace settings
   - **macOS:** `~/Library/Application Support/Cursor/User/globalStorage/mcp.json`
   - **Windows:** `%APPDATA%\Cursor\User\globalStorage\mcp.json`

   Create or edit the MCP configuration file and add:

   ```json
   {
     "mcpServers": {
       "oracle-school": {
         "command": "docker",
         "args": [
           "exec",
           "-i",
           "oracle-mcp-server",
           "python",
           "src/server.py"
         ]
       }
     }
   }
   ```

### Option 2: Using Docker Run (Alternative)

If you prefer to run a new container instance for each connection:

```json
{
  "mcpServers": {
    "oracle-school": {
      "command": "docker",
      "args": [
        "run",
        "-i",
        "--rm",
        "--network", "oracle_mcp_default",
        "-e", "ORACLE_USER=SCHOOLMGMT",
        "-e", "ORACLE_PASSWORD=School2025!",
        "-e", "ORACLE_HOST=host.docker.internal",
        "-e", "ORACLE_PORT=1521",
        "-e", "ORACLE_SERVICE_NAME=FREEPDB1",
        "oracle_mcp-oracle-mcp-server:latest"
      ]
    }
  }
}
```

### Option 3: Using Docker Compose (Alternative)

```json
{
  "mcpServers": {
    "oracle-school": {
      "command": "docker-compose",
      "args": [
        "-f",
        "/home/bao/Work/oracle_mcp/docker-compose.yml",
        "exec",
        "-T",
        "oracle-mcp-server",
        "python",
        "src/server.py"
      ],
      "cwd": "/home/bao/Work/oracle_mcp"
    }
  }
}
```

### Option 4: Direct Python (If Not Using Docker)

If you prefer to run the server directly without Docker:

```json
{
  "mcpServers": {
    "oracle-school": {
      "command": "/home/bao/Work/oracle_mcp/venv/bin/python",
      "args": ["/home/bao/Work/oracle_mcp/src/server.py"],
      "cwd": "/home/bao/Work/oracle_mcp",
      "env": {
        "ORACLE_USER": "SCHOOLMGMT",
        "ORACLE_PASSWORD": "School2025!",
        "ORACLE_HOST": "localhost",
        "ORACLE_PORT": "1521",
        "ORACLE_SERVICE_NAME": "FREEPDB1"
      }
    }
  }
}
```

## Finding Cursor's MCP Configuration Location

If you're unsure where Cursor stores its MCP configuration:

1. **Check Cursor Settings UI:**
   - Open Settings (`Ctrl+,` or `Cmd+,`)
   - Search for "MCP" or "Model Context Protocol"
   - Look for a configuration section or file path

2. **Check Common Locations:**
   ```bash
   # Linux/WSL2
   ls -la ~/.config/Cursor/User/globalStorage/
   
   # Check for mcp.json or similar files
   find ~/.config/Cursor -name "*mcp*" -type f 2>/dev/null
   ```

3. **Check Workspace Settings:**
   - Look for `.cursor/` or `.vscode/` folder in your workspace
   - Check for `settings.json` files

## Verifying the Connection

1. **Restart Cursor** after making configuration changes

2. **Check MCP Status:**
   - Look for MCP server status in Cursor's status bar
   - Check the output panel for MCP connection logs

3. **Test the Connection:**
   - Try asking Cursor to query your Oracle database
   - Example: "Query all teachers from the database"
   - Cursor should be able to use the MCP tools to interact with your database

## Troubleshooting

### Container Not Found

If you get "container not found" errors:

```bash
# Check container name
docker ps --format "table {{.Names}}\t{{.Status}}"

# Make sure the container is running
docker-compose ps
```

### Permission Issues

If Docker commands fail:

```bash
# Add your user to docker group (Linux)
sudo usermod -aG docker $USER
# Then log out and back in
```

### Connection Timeout

If the MCP server doesn't connect:

1. **Check container logs:**
   ```bash
   docker-compose logs oracle-mcp-server
   ```

2. **Test the server manually:**
   ```bash
   docker exec -it oracle-mcp-server python src/server.py
   ```

3. **Verify database connection:**
   ```bash
   docker exec -it oracle-mcp-server python test_connection.py
   ```

### Path Issues

Make sure all paths in the configuration are absolute paths, not relative paths.

## Example Usage in Cursor

Once connected, you can ask Cursor:

- "Get all students from the database"
- "Show me classes for the 2024/2025 academic year"
- "Query the database for teachers with salary above 50000"
- "Get the schedule for student ID 1000"

Cursor will use the MCP tools to query your Oracle database and return the results.

## Additional Resources

- See `USAGE.md` for detailed information about available MCP tools
- See `DOCKER.md` for Docker-specific configuration
- See `README.md` for general setup information

