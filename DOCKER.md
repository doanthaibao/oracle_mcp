# Docker Setup for Oracle MCP Server

This guide explains how to build and run the Oracle MCP Server using Docker.

## Prerequisites

- Docker installed and running
- Docker Compose (optional, for easier management)

## Oracle Instant Client

The `oracledb` Python library supports two modes:

1. **Thin Mode** (default) - No Oracle Instant Client required, works out of the box
2. **Thick Mode** - Requires Oracle Instant Client, offers better performance

**By default, the Docker image uses thin mode**, which works without any additional setup. If you need thick mode for better performance, see the [Installing Oracle Instant Client](#installing-oracle-instant-client) section below.

## Quick Start

### Option 1: Using Docker Compose (Recommended)

1. **Create a `.env` file** with your database credentials:
   ```bash
   cp config.example.env .env
   # Edit .env with your Oracle database credentials
   ```

2. **Build and run:**
   ```bash
   docker-compose up --build
   ```

3. **Run in detached mode:**
   ```bash
   docker-compose up -d
   ```

4. **View logs:**
   ```bash
   docker-compose logs -f
   ```

5. **Stop the container:**
   ```bash
   docker-compose down
   ```

### Option 2: Using Docker directly

**Without Oracle Instant Client (thin mode - recommended for quick start):**
```bash
./docker-build.sh oracle-mcp-server
```

**With Oracle Instant Client:**
```bash
# First, download instantclient-basic-linux.x64-*.zip from Oracle website
./docker-build.sh oracle-mcp-server instantclient-basic-linux.x64-21.13.0.0.0dbru.zip
```

**Or build manually:**
```bash
docker build -t oracle-mcp-server .
```

2. **Run the container:**
   ```bash
   docker run -it --rm \
     -e ORACLE_USER=your_username \
     -e ORACLE_PASSWORD=your_password \
     -e ORACLE_HOST=host.docker.internal \
     -e ORACLE_PORT=1521 \
     -e ORACLE_SERVICE_NAME=XE \
     oracle-mcp-server
   ```

   Or use a connection string:
   ```bash
   docker run -it --rm \
     -e ORACLE_CONNECTION_STRING="username/password@host:port/service" \
     oracle-mcp-server
   ```

## Installing Oracle Instant Client (Optional)

For better performance, you can install Oracle Instant Client to enable thick mode:

### Method 1: Download and Copy (Recommended)

1. **Download Oracle Instant Client Basic Package:**
   - Visit: https://www.oracle.com/database/technologies/instant-client/linux-x86-64-downloads.html
   - Accept the license agreement
   - Download `instantclient-basic-linux.x64-21.13.0.0.0dbru.zip` (or latest version)

2. **Place the zip file in the project directory** (same directory as Dockerfile)

3. **Build with Instant Client:**
   ```bash
   docker build \
     --build-arg INSTALL_CLIENT=true \
     --build-arg ORACLE_CLIENT_FILE=instantclient-basic-linux.x64-21.13.0.0.0dbru.zip \
     -t oracle-mcp-server .
   ```
   
   Replace `instantclient-basic-linux.x64-21.13.0.0.0dbru.zip` with your actual filename.

### Method 2: Manual Installation in Container

If you prefer to install it manually after building:

```bash
# Build base image
docker build -t oracle-mcp-server .

# Run container with volume mount
docker run -it --rm \
  -v /path/to/instantclient-basic.zip:/tmp/client.zip \
  oracle-mcp-server bash

# Inside container:
unzip /tmp/client.zip -d /opt/oracle
export LD_LIBRARY_PATH=/opt/oracle/instantclient_21_13:$LD_LIBRARY_PATH
```

## Configuration

### Environment Variables

You can configure the database connection using environment variables:

- `ORACLE_USER` - Database username
- `ORACLE_PASSWORD` - Database password
- `ORACLE_HOST` - Database host (use `host.docker.internal` for host machine)
- `ORACLE_PORT` - Database port (default: 1521)
- `ORACLE_SERVICE_NAME` - Service name or SID
- `ORACLE_CONNECTION_STRING` - Full connection string (overrides above)

### Connecting to Oracle Database

#### Oracle on Host Machine

If your Oracle database is running on the host machine:

```yaml
# In docker-compose.yml
network_mode: host
```

Or use `host.docker.internal` (Linux/Windows):
```bash
-e ORACLE_HOST=host.docker.internal
```

#### Oracle in Another Container

If Oracle is running in another Docker container:

1. Create a shared network:
   ```bash
   docker network create oracle-network
   ```

2. Connect both containers to the network:
   ```yaml
   # In docker-compose.yml
   networks:
     - oracle-network
   ```

3. Use the container name as the host:
   ```bash
   -e ORACLE_HOST=oracle-container-name
   ```

#### Oracle on Remote Server

Simply use the remote server's IP or hostname:
```bash
-e ORACLE_HOST=remote-server.example.com
```

## Building Custom Images

### Build Arguments

- `INSTALL_CLIENT` - Set to `true` to install Oracle Instant Client (requires client zip file)
- `ORACLE_CLIENT_FILE` - Name of the Oracle client zip file (default: `instantclient-basic-linux.x64-*.zip`)

Example:
```bash
docker build \
  --build-arg INSTALL_CLIENT=true \
  --build-arg ORACLE_CLIENT_FILE=instantclient-basic-linux.x64-21.13.0.0.0dbru.zip \
  -t oracle-mcp-server .
```

Available Oracle Instant Client versions: https://www.oracle.com/database/technologies/instant-client/downloads.html

## Troubleshooting

### Connection Issues

1. **Check if Oracle is accessible from container:**
   ```bash
   docker run -it --rm oracle-mcp-server ping <oracle-host>
   ```

2. **Test connection manually:**
   ```bash
   docker run -it --rm \
     -e ORACLE_USER=... \
     -e ORACLE_PASSWORD=... \
     oracle-mcp-server \
     python test_connection.py
   ```

3. **View container logs:**
   ```bash
   docker logs oracle-mcp-server
   ```

### Oracle Instant Client Issues

If you encounter library errors:

1. Verify the Oracle client version matches your database
2. Check that `LD_LIBRARY_PATH` is set correctly
3. Ensure the instant client files are properly extracted

### Permission Issues

The container runs as a non-root user (`appuser`) for security. If you need to modify files:

```bash
docker exec -u root -it oracle-mcp-server bash
```

## Using with MCP Clients

When configuring your MCP client (e.g., Claude Desktop), use Docker to run the server:

```json
{
  "mcpServers": {
    "oracle-school": {
      "command": "docker",
      "args": [
        "run",
        "-i",
        "--rm",
        "-e", "ORACLE_USER=your_username",
        "-e", "ORACLE_PASSWORD=your_password",
        "-e", "ORACLE_HOST=host.docker.internal",
        "-e", "ORACLE_PORT=1521",
        "-e", "ORACLE_SERVICE_NAME=XE",
        "oracle-mcp-server"
      ]
    }
  }
}
```

Or use docker-compose:
```json
{
  "mcpServers": {
    "oracle-school": {
      "command": "docker-compose",
      "args": ["-f", "/path/to/docker-compose.yml", "run", "--rm", "oracle-mcp-server"],
      "cwd": "/path/to/oracle_mcp"
    }
  }
}
```

## Production Considerations

1. **Use secrets management** instead of environment variables for passwords
2. **Set resource limits** in docker-compose.yml:
   ```yaml
   deploy:
     resources:
       limits:
         cpus: '1'
         memory: 512M
   ```

3. **Use health checks:**
   ```yaml
   healthcheck:
     test: ["CMD", "python", "test_connection.py"]
     interval: 30s
     timeout: 10s
     retries: 3
   ```

4. **Enable logging:**
   ```yaml
   logging:
     driver: "json-file"
     options:
       max-size: "10m"
       max-file: "3"
   ```

