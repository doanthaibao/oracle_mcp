# Oracle MCP Server - Usage Guide

## Setup

1. **Create and activate virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Linux/macOS
   # or: venv\Scripts\activate  # On Windows
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
   
   **Or use the setup script:**
   ```bash
   ./setup.sh
   ```

3. **Configure database connection:**
   ```bash
   cp config.example.env .env
   # Edit .env with your database credentials
   ```

4. **Test the connection:**
   ```bash
   python test_connection.py
   ```

## MCP Client Configuration

### Claude Desktop

Add this to your Claude Desktop configuration file (usually `~/Library/Application Support/Claude/claude_desktop_config.json` on macOS or `%APPDATA%\Claude\claude_desktop_config.json` on Windows):

**Important:** When configuring the MCP client, use the Python interpreter from the virtual environment:

```json
{
  "mcpServers": {
    "oracle-school": {
      "command": "/absolute/path/to/oracle_mcp/venv/bin/python",
      "args": ["/absolute/path/to/oracle_mcp/src/server.py"],
      "env": {
        "ORACLE_USER": "your_username",
        "ORACLE_PASSWORD": "your_password",
        "ORACLE_HOST": "localhost",
        "ORACLE_PORT": "1521",
        "ORACLE_SERVICE_NAME": "XE"
      }
    }
  }
}
```

Or use a `.env` file in the project directory:

```json
{
  "mcpServers": {
    "oracle-school": {
      "command": "/absolute/path/to/oracle_mcp/venv/bin/python",
      "args": ["/absolute/path/to/oracle_mcp/src/server.py"],
      "cwd": "/absolute/path/to/oracle_mcp"
    }
  }
}
```

**Note:** On Windows, use `venv\Scripts\python.exe` instead of `venv/bin/python`.

## Available Tools

### 1. query_database
Execute any SQL query against the database.

**Parameters:**
- `query` (required): SQL query string
- `params` (optional): Dictionary of parameters for parameterized queries

**Example:**
```json
{
  "query": "SELECT COUNT(*) as total_students FROM students WHERE status = :status",
  "params": {"status": "Active"}
}
```

### 2. get_teachers
Get teacher information.

**Parameters:**
- `teacher_id` (optional): Filter by teacher ID
- `search_name` (optional): Search by name (partial match)
- `email` (optional): Filter by email

**Example:**
```json
{
  "search_name": "Maria"
}
```

### 3. get_students
Get student information.

**Parameters:**
- `student_id` (optional): Filter by student ID
- `search_name` (optional): Search by name (partial match)
- `email` (optional): Filter by email
- `status` (optional): Filter by status (Active, Graduated, Dropped)

**Example:**
```json
{
  "status": "Active"
}
```

### 4. get_subjects
Get subject/course information.

**Parameters:**
- `subject_id` (optional): Filter by subject ID
- `subject_code` (optional): Filter by subject code (e.g., "MATH101")
- `search_name` (optional): Search by subject name (partial match)

**Example:**
```json
{
  "subject_code": "MATH101"
}
```

### 5. get_classes
Get class information with teacher and subject details.

**Parameters:**
- `class_id` (optional): Filter by class ID
- `teacher_id` (optional): Filter by teacher ID
- `subject_id` (optional): Filter by subject ID
- `academic_year` (optional): Filter by academic year (e.g., "2024/2025")
- `semester` (optional): Filter by semester ("1" or "2")

**Example:**
```json
{
  "academic_year": "2024/2025",
  "semester": "1"
}
```

### 6. get_enrollments
Get student enrollment information.

**Parameters:**
- `enrollment_id` (optional): Filter by enrollment ID
- `student_id` (optional): Get all enrollments for a student
- `class_id` (optional): Get all enrollments for a class

**Example:**
```json
{
  "student_id": 1000
}
```

### 7. get_lessons
Get lesson/timetable information.

**Parameters:**
- `lesson_id` (optional): Filter by lesson ID
- `class_id` (optional): Filter by class ID
- `start_date` (optional): Filter from date (YYYY-MM-DD)
- `end_date` (optional): Filter until date (YYYY-MM-DD)

**Example:**
```json
{
  "class_id": 1,
  "start_date": "2024-11-01",
  "end_date": "2024-11-30"
}
```

### 8. get_student_schedule
Get a complete schedule for a student.

**Parameters:**
- `student_id` (required): Student ID
- `start_date` (optional): Filter lessons from date (YYYY-MM-DD)
- `end_date` (optional): Filter lessons until date (YYYY-MM-DD)

**Example:**
```json
{
  "student_id": 1000,
  "start_date": "2024-11-01"
}
```

## Example Queries

### Get all active students
Use the `get_students` tool with `status: "Active"`

### Get classes for a specific teacher
Use the `get_classes` tool with `teacher_id: 1`

### Get a student's complete schedule
Use the `get_student_schedule` tool with `student_id: 1000`

### Get all lessons for next week
Use the `get_lessons` tool with appropriate `start_date` and `end_date`

### Custom complex query
Use the `query_database` tool for any custom SQL query, such as:
```sql
SELECT 
    s.first_name || ' ' || s.last_name AS student_name,
    COUNT(e.class_id) AS num_classes,
    AVG(e.final_grade) AS avg_grade
FROM students s
LEFT JOIN enrollments e ON s.student_id = e.student_id
WHERE s.status = 'Active'
GROUP BY s.student_id, s.first_name, s.last_name
HAVING COUNT(e.class_id) > 0
ORDER BY avg_grade DESC
```

## Troubleshooting

### Connection Issues
- Verify your database credentials in `.env`
- Ensure Oracle database is running and accessible
- Check firewall settings if connecting to remote database
- Verify the service name or SID is correct

### Import Errors
- Make sure all dependencies are installed: `pip install -r requirements.txt`
- Ensure you're using Python 3.8 or higher
- For Oracle Instant Client issues, see [Oracle Instant Client documentation](https://www.oracle.com/database/technologies/instant-client.html)

### Query Errors
- Check SQL syntax (Oracle-specific syntax may differ from other databases)
- Verify table and column names match your schema
- Use parameterized queries to avoid SQL injection


