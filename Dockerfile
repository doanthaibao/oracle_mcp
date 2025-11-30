# Oracle MCP Server Dockerfile
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies for Oracle Instant Client
RUN apt-get update && apt-get install -y \
    curl \
    unzip \
    libaio1t64 \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Set Oracle Instant Client version (adjust as needed)
# Note: You may need to accept Oracle license terms and download manually
# See DOCKER.md for alternative installation methods
ARG ORACLE_CLIENT_VERSION=21.13.0.0.0

# Create Oracle directory
RUN mkdir -p /opt/oracle

# Option 1: Download Oracle Instant Client (requires accepting license)
# Uncomment and adjust URL if you have direct download access
# RUN cd /opt/oracle && \
#     wget --no-check-certificate \
#         "https://download.oracle.com/otn_software/linux/instantclient/${ORACLE_CLIENT_VERSION}/instantclient-basic-linux.x64-${ORACLE_CLIENT_VERSION}dbru.zip" \
#         -O instantclient-basic.zip && \
#     unzip instantclient-basic.zip && \
#     rm -f instantclient-basic.zip && \
#     cd instantclient_* && \
#     rm -f *jdbc* *occi* *mysql* *README *jar uidrvci genezi adrci && \
#     echo /opt/oracle/instantclient_* > /etc/ld.so.conf.d/oracle-instantclient.conf && \
#     ldconfig

# Option 2: Use oracledb's thin mode (no Instant Client required)
# This is the default - oracledb will use thin mode if Instant Client is not found
# For production with better performance, install Instant Client using Option 1 or 3

# Option 3: Copy pre-downloaded Instant Client (recommended for production)
# To install Instant Client, use the docker-build.sh script or build with:
# docker build --build-arg ORACLE_CLIENT_FILE=instantclient-basic-linux.x64-21.13.0.0.0dbru.zip -t oracle-mcp-server .
# If ORACLE_CLIENT_FILE is not provided, the build will use thin mode (no Instant Client needed)
ARG ORACLE_CLIENT_FILE

# Copy requirements first for better caching (moved up to ensure it exists)
# This also serves as a placeholder for the Oracle client check
COPY requirements.txt .

# Copy Oracle client file if provided
# Uncomment the next line and set ORACLE_CLIENT_FILE build arg if you have the client file
# Or use docker-build.sh script which handles this automatically
# COPY ${ORACLE_CLIENT_FILE} /tmp/oracle-client.zip

# Install Instant Client if file was provided and is valid
# Check if Oracle client file exists and has valid size
RUN if [ -f /tmp/oracle-client.zip ] 2>/dev/null; then \
        FILE_SIZE=$(stat -c%s /tmp/oracle-client.zip 2>/dev/null || echo 0) && \
        if [ "$FILE_SIZE" -gt 1000 ]; then \
            cd /opt/oracle && \
            unzip -q /tmp/oracle-client.zip && \
            rm -f /tmp/oracle-client.zip && \
            ORACLE_CLIENT_DIR=$(ls -d /opt/oracle/instantclient_* | head -1) && \
            cd "$ORACLE_CLIENT_DIR" && \
            rm -f *jdbc* *occi* *mysql* *README *jar uidrvci genezi adrci 2>/dev/null || true && \
            echo "$ORACLE_CLIENT_DIR" > /etc/ld.so.conf.d/oracle-instantclient.conf && \
            ldconfig && \
            echo "Oracle Instant Client installed in $ORACLE_CLIENT_DIR"; \
        else \
            echo "Oracle client file appears invalid - using thin mode"; \
            rm -f /tmp/oracle-client.zip; \
        fi \
    else \
        echo "Oracle Instant Client not provided - will use oracledb thin mode"; \
        rm -f /tmp/oracle-client.zip 2>/dev/null || true; \
    fi

# Set environment variables for Oracle (will be set automatically if Instant Client is installed)
# ENV LD_LIBRARY_PATH=/opt/oracle/instantclient_21_13:$LD_LIBRARY_PATH
# ENV ORACLE_HOME=/opt/oracle/instantclient_21_13

# Install Python dependencies (requirements.txt already copied above)
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY src/ ./src/
COPY config.example.env .

# Create a non-root user for security
RUN useradd -m -u 1000 appuser && \
    chown -R appuser:appuser /app

# Switch to non-root user
USER appuser

# Expose any ports if needed (MCP uses stdio, but keeping for flexibility)
# EXPOSE 8000

# Default command
CMD ["python", "src/server.py"]

