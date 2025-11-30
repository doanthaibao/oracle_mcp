#!/bin/bash
# Docker build script for Oracle MCP Server
# Handles optional Oracle Instant Client installation

set -e

IMAGE_NAME="${1:-oracle-mcp-server}"
ORACLE_CLIENT_FILE="${2}"

echo "Building Oracle MCP Server Docker image..."
echo "Image name: $IMAGE_NAME"

if [ -n "$ORACLE_CLIENT_FILE" ] && [ -f "$ORACLE_CLIENT_FILE" ]; then
    echo "Building with Oracle Instant Client: $ORACLE_CLIENT_FILE"
    CLIENT_FILENAME=$(basename "$ORACLE_CLIENT_FILE")
    
    # Copy the file to current directory for Docker build context
    cp "$ORACLE_CLIENT_FILE" "./$CLIENT_FILENAME"
    
    docker build \
        --build-arg ORACLE_CLIENT_FILE="$CLIENT_FILENAME" \
        -t "$IMAGE_NAME" \
        .
    
    # Clean up copied file
    rm -f "./$CLIENT_FILENAME"
else
    echo "Building without Oracle Instant Client (will use thin mode)"
    echo "To include Instant Client, run:"
    echo "  ./docker-build.sh $IMAGE_NAME path/to/instantclient-basic-linux.x64-*.zip"
    
    # Create a temporary Dockerfile without the COPY command for Oracle client
    # We'll comment out the COPY line and the file check will handle it
    sed 's/^COPY \${ORACLE_CLIENT_FILE}/# COPY \${ORACLE_CLIENT_FILE}/' Dockerfile > Dockerfile.tmp
    docker build -f Dockerfile.tmp -t "$IMAGE_NAME" .
    rm -f Dockerfile.tmp
fi

echo ""
echo "Build complete! Image: $IMAGE_NAME"
echo ""
echo "To run:"
echo "  docker run -it --rm \\"
echo "    -e ORACLE_USER=your_user \\"
echo "    -e ORACLE_PASSWORD=your_password \\"
echo "    -e ORACLE_HOST=host.docker.internal \\"
echo "    $IMAGE_NAME"

