#!/bin/bash
# Helper script to download Oracle Instant Client for Docker build
# This script helps download the Oracle Instant Client which requires
# accepting the license agreement

set -e

ORACLE_CLIENT_VERSION="${1:-21.13.0.0.0}"
DOWNLOAD_DIR="${2:-.}"

echo "Oracle Instant Client Download Helper"
echo "======================================"
echo ""
echo "Version: ${ORACLE_CLIENT_VERSION}"
echo "Download directory: ${DOWNLOAD_DIR}"
echo ""
echo "NOTE: Oracle Instant Client requires accepting the license agreement."
echo "You need to download it manually from:"
echo "https://www.oracle.com/database/technologies/instant-client/linux-x86-64-downloads.html"
echo ""
echo "After downloading, place the file in the current directory and run:"
echo "  docker build --build-arg ORACLE_CLIENT_FILE=instantclient-basic-linux.x64-${ORACLE_CLIENT_VERSION}dbru.zip -t oracle-mcp-server ."
echo ""
echo "Or use the COPY method in Dockerfile (Option 3) by placing the zip file"
echo "in the same directory as the Dockerfile."
echo ""
echo "Alternative: Use oracledb thin mode (no Instant Client needed)"
echo "The server will work without Instant Client using thin mode,"
echo "though thick mode (with Instant Client) offers better performance."

