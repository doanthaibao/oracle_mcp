# Oracle MCP Server

A Model Context Protocol (MCP) server for querying Oracle School Management Database.

## Features

- Connect to Oracle database
- Query all tables: teachers, subjects, classes, students, enrollments, lessons
- Execute custom SQL queries
- View database schema information

## Installation

### Prerequisites

1. **Python 3.8 or higher**
2. **Oracle Instant Client** - Download and install from [Oracle's website](https://www.oracle.com/database/technologies/instant-client.html)
   - Extract to a directory (e.g., `/opt/oracle/instantclient_21_1`)
   - Set `LD_LIBRARY_PATH` environment variable:
     ```bash
     export LD_LIBRARY_PATH=/opt/oracle/instantclient_21_1:$LD_LIBRARY_PATH
     ```
   - Or use `oracledb.init_oracle_client()` in your code (see Oracle documentation)

### Install Dependencies

**Important:** This project uses a Python virtual environment to avoid conflicts with system packages.

1. **Create a virtual environment:**
   ```bash
   python3 -m venv venv
   ```

2. **Activate the virtual environment:**
   ```bash
   # On Linux/macOS:
   source venv/bin/activate
   
   # On Windows:
   venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

   **Alternative:** Use the setup script which does all of the above:
   ```bash
   ./setup.sh
   ```

### Configure Database Connection

1. Copy the example configuration file:
   ```bash
   cp config.example.env .env
   ```

2. Edit `.env` with your database credentials:
   ```env
   ORACLE_USER=your_username
   ORACLE_PASSWORD=your_password
   ORACLE_HOST=localhost
   ORACLE_PORT=1521
   ORACLE_SERVICE_NAME=XE
   ```

3. Test the connection (make sure virtual environment is activated):
   ```bash
   source venv/bin/activate  # if not already activated
   python test_connection.py
   ```

## Configuration

Create a `.env` file in the project root:

```env
ORACLE_USER=your_username
ORACLE_PASSWORD=your_password
ORACLE_HOST=localhost
ORACLE_PORT=1521
ORACLE_SERVICE_NAME=your_service_name
# OR use ORACLE_CONNECTION_STRING instead:
# ORACLE_CONNECTION_STRING=your_username/your_password@host:port/service_name
```

## Usage

### Running the Server

**Important:** Always activate the virtual environment first:

```bash
source venv/bin/activate  # On Linux/macOS
# or
venv\Scripts\activate     # On Windows
```

The MCP server communicates via stdio, so it's typically started by an MCP client:

```bash
python src/server.py
```

For testing, you can run it directly, but it expects MCP protocol messages on stdin.

### Testing the Connection

Before using the MCP server, test your database connection (with virtual environment activated):

```bash
source venv/bin/activate  # if not already activated
python test_connection.py
```

This will verify:
- Database connectivity
- Basic table access
- Sample data retrieval

## MCP Tools

The server provides the following tools:

- `query_database` - Execute custom SQL queries
- `get_teachers` - Get all teachers or search by criteria
- `get_students` - Get all students or search by criteria
- `get_classes` - Get all classes or filter by academic year/semester
- `get_subjects` - Get all subjects
- `get_enrollments` - Get enrollments for a student or class
- `get_lessons` - Get lessons for a class or date range
- `get_student_schedule` - Get a student's complete schedule

## Docker Deployment

The project includes Docker support for easy deployment. See [DOCKER.md](DOCKER.md) for detailed instructions.

**Quick start with Docker:**
```bash
# Build without Oracle Instant Client (uses thin mode)
./docker-build.sh oracle-mcp-server

# Or use docker-compose
docker-compose up --build
```

## Connecting to Cursor IDE

To connect this MCP server to Cursor IDE, see [CURSOR_SETUP.md](CURSOR_SETUP.md) for detailed instructions.

**Quick setup:**
1. Ensure Docker container is running: `docker-compose up -d`
2. Add the MCP server configuration to Cursor's settings (see `cursor-config.json` for reference)
3. Restart Cursor to load the MCP server

## Database Schema

The server connects to a school management database with the following tables:

- `teachers` - Teacher information
- `subjects` - Subject/course information
- `classes` - Class instances (teacher + subject + semester)
- `students` - Student information
- `enrollments` - Student-class enrollments
- `lessons` - Lesson/timetable entries

