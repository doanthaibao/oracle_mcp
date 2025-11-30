#!/usr/bin/env python3
"""
Oracle MCP Server for School Management Database
"""
import asyncio
import os
import sys
from typing import Any, Optional
from dotenv import load_dotenv
import oracledb

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import (
    Tool,
    TextContent
)

# Load environment variables
load_dotenv()

# Database connection configuration
DB_CONFIG = {
    "user": os.getenv("ORACLE_USER", ""),
    "password": os.getenv("ORACLE_PASSWORD", ""),
    "dsn": os.getenv("ORACLE_CONNECTION_STRING") or 
          f"{os.getenv('ORACLE_HOST', 'localhost')}:{os.getenv('ORACLE_PORT', '1521')}/{os.getenv('ORACLE_SERVICE_NAME', 'XE')}"
}

# Initialize MCP server
app = Server("oracle-school-mcp")

# Global connection pool
pool: Optional[oracledb.ConnectionPool] = None


def _get_connection_pool():
    """Get or create the database connection pool (synchronous)"""
    global pool
    if pool is None:
        try:
            pool = oracledb.create_pool(
                user=DB_CONFIG["user"],
                password=DB_CONFIG["password"],
                dsn=DB_CONFIG["dsn"],
                min=1,
                max=5,
                increment=1
            )
        except Exception as e:
            raise Exception(f"Failed to create connection pool: {str(e)}")
    return pool


def _execute_query_sync(query: str, params: Optional[dict] = None) -> list[dict]:
    """Execute a SQL query synchronously and return results as a list of dictionaries"""
    pool = _get_connection_pool()
    conn = None
    try:
        conn = pool.acquire()
        cursor = conn.cursor()
        
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        
        # Get column names
        columns = [desc[0] for desc in cursor.description] if cursor.description else []
        
        # Fetch all rows
        rows = cursor.fetchall()
        
        # Convert to list of dictionaries
        results = []
        for row in rows:
            row_dict = {}
            for i, col in enumerate(columns):
                value = row[i]
                # Convert Oracle-specific types to Python types
                if hasattr(value, 'read'):
                    value = value.read()
                # Convert datetime objects to strings for JSON serialization
                if hasattr(value, 'isoformat'):
                    value = value.isoformat()
                row_dict[col] = value
            results.append(row_dict)
        
        cursor.close()
        return results
    
    except Exception as e:
        raise Exception(f"Query execution failed: {str(e)}")
    
    finally:
        if conn:
            pool.release(conn)


async def execute_query(query: str, params: Optional[dict] = None) -> list[dict]:
    """Execute a SQL query asynchronously and return results as a list of dictionaries"""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, _execute_query_sync, query, params)


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List all available tools"""
    return [
        Tool(
            name="query_database",
            description="Execute a custom SQL query against the Oracle database. Use this for complex queries or when other tools don't meet your needs.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The SQL query to execute"
                    },
                    "params": {
                        "type": "object",
                        "description": "Optional parameters for parameterized queries (as a JSON object)",
                        "additionalProperties": True
                    }
                },
                "required": ["query"]
            }
        ),
        Tool(
            name="get_teachers",
            description="Get teachers from the database. Can filter by teacher_id, name, or email.",
            inputSchema={
                "type": "object",
                "properties": {
                    "teacher_id": {
                        "type": "number",
                        "description": "Optional: Filter by specific teacher ID"
                    },
                    "search_name": {
                        "type": "string",
                        "description": "Optional: Search by first or last name (partial match)"
                    },
                    "email": {
                        "type": "string",
                        "description": "Optional: Filter by email address"
                    }
                }
            }
        ),
        Tool(
            name="get_students",
            description="Get students from the database. Can filter by student_id, name, email, or status.",
            inputSchema={
                "type": "object",
                "properties": {
                    "student_id": {
                        "type": "number",
                        "description": "Optional: Filter by specific student ID"
                    },
                    "search_name": {
                        "type": "string",
                        "description": "Optional: Search by first or last name (partial match)"
                    },
                    "email": {
                        "type": "string",
                        "description": "Optional: Filter by email address"
                    },
                    "status": {
                        "type": "string",
                        "description": "Optional: Filter by status (Active, Graduated, Dropped)",
                        "enum": ["Active", "Graduated", "Dropped"]
                    }
                }
            }
        ),
        Tool(
            name="get_subjects",
            description="Get all subjects or filter by subject_id, subject_code, or subject_name.",
            inputSchema={
                "type": "object",
                "properties": {
                    "subject_id": {
                        "type": "number",
                        "description": "Optional: Filter by specific subject ID"
                    },
                    "subject_code": {
                        "type": "string",
                        "description": "Optional: Filter by subject code (e.g., 'MATH101')"
                    },
                    "search_name": {
                        "type": "string",
                        "description": "Optional: Search by subject name (partial match)"
                    }
                }
            }
        ),
        Tool(
            name="get_classes",
            description="Get classes from the database. Can filter by class_id, teacher_id, subject_id, academic_year, or semester.",
            inputSchema={
                "type": "object",
                "properties": {
                    "class_id": {
                        "type": "number",
                        "description": "Optional: Filter by specific class ID"
                    },
                    "teacher_id": {
                        "type": "number",
                        "description": "Optional: Filter by teacher ID"
                    },
                    "subject_id": {
                        "type": "number",
                        "description": "Optional: Filter by subject ID"
                    },
                    "academic_year": {
                        "type": "string",
                        "description": "Optional: Filter by academic year (e.g., '2024/2025')"
                    },
                    "semester": {
                        "type": "string",
                        "description": "Optional: Filter by semester ('1' or '2')",
                        "enum": ["1", "2"]
                    }
                }
            }
        ),
        Tool(
            name="get_enrollments",
            description="Get student enrollments. Can filter by enrollment_id, student_id, or class_id.",
            inputSchema={
                "type": "object",
                "properties": {
                    "enrollment_id": {
                        "type": "number",
                        "description": "Optional: Filter by specific enrollment ID"
                    },
                    "student_id": {
                        "type": "number",
                        "description": "Optional: Get all enrollments for a specific student"
                    },
                    "class_id": {
                        "type": "number",
                        "description": "Optional: Get all enrollments for a specific class"
                    }
                }
            }
        ),
        Tool(
            name="get_lessons",
            description="Get lessons/timetable entries. Can filter by lesson_id, class_id, or date range.",
            inputSchema={
                "type": "object",
                "properties": {
                    "lesson_id": {
                        "type": "number",
                        "description": "Optional: Filter by specific lesson ID"
                    },
                    "class_id": {
                        "type": "number",
                        "description": "Optional: Get all lessons for a specific class"
                    },
                    "start_date": {
                        "type": "string",
                        "description": "Optional: Filter lessons from this date (YYYY-MM-DD format)"
                    },
                    "end_date": {
                        "type": "string",
                        "description": "Optional: Filter lessons until this date (YYYY-MM-DD format)"
                    }
                }
            }
        ),
        Tool(
            name="get_student_schedule",
            description="Get a complete schedule for a student, including all classes, teachers, and lessons. Uses the vw_student_schedule view if available.",
            inputSchema={
                "type": "object",
                "properties": {
                    "student_id": {
                        "type": "number",
                        "description": "The student ID to get the schedule for",
                        "required": True
                    },
                    "start_date": {
                        "type": "string",
                        "description": "Optional: Filter lessons from this date (YYYY-MM-DD format)"
                    },
                    "end_date": {
                        "type": "string",
                        "description": "Optional: Filter lessons until this date (YYYY-MM-DD format)"
                    }
                },
                "required": ["student_id"]
            }
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool calls"""
    try:
        if name == "query_database":
            query = arguments.get("query")
            params = arguments.get("params")
            results = await execute_query(query, params)
            return [TextContent(
                type="text",
                text=f"Query executed successfully. Results:\n\n{format_results(results)}"
            )]
        
        elif name == "get_teachers":
            conditions = []
            params = {}
            
            if arguments.get("teacher_id"):
                conditions.append("teacher_id = :teacher_id")
                params["teacher_id"] = arguments["teacher_id"]
            
            if arguments.get("search_name"):
                conditions.append("(UPPER(first_name) LIKE UPPER(:search_name) OR UPPER(last_name) LIKE UPPER(:search_name))")
                params["search_name"] = f"%{arguments['search_name']}%"
            
            if arguments.get("email"):
                conditions.append("email = :email")
                params["email"] = arguments["email"]
            
            where_clause = " WHERE " + " AND ".join(conditions) if conditions else ""
            query = f"SELECT * FROM teachers{where_clause} ORDER BY last_name, first_name"
            
            results = await execute_query(query, params if params else None)
            return [TextContent(
                type="text",
                text=f"Found {len(results)} teacher(s):\n\n{format_results(results)}"
            )]
        
        elif name == "get_students":
            conditions = []
            params = {}
            
            if arguments.get("student_id"):
                conditions.append("student_id = :student_id")
                params["student_id"] = arguments["student_id"]
            
            if arguments.get("search_name"):
                conditions.append("(UPPER(first_name) LIKE UPPER(:search_name) OR UPPER(last_name) LIKE UPPER(:search_name))")
                params["search_name"] = f"%{arguments['search_name']}%"
            
            if arguments.get("email"):
                conditions.append("email = :email")
                params["email"] = arguments["email"]
            
            if arguments.get("status"):
                conditions.append("status = :status")
                params["status"] = arguments["status"]
            
            where_clause = " WHERE " + " AND ".join(conditions) if conditions else ""
            query = f"SELECT * FROM students{where_clause} ORDER BY last_name, first_name"
            
            results = await execute_query(query, params if params else None)
            return [TextContent(
                type="text",
                text=f"Found {len(results)} student(s):\n\n{format_results(results)}"
            )]
        
        elif name == "get_subjects":
            conditions = []
            params = {}
            
            if arguments.get("subject_id"):
                conditions.append("subject_id = :subject_id")
                params["subject_id"] = arguments["subject_id"]
            
            if arguments.get("subject_code"):
                conditions.append("subject_code = :subject_code")
                params["subject_code"] = arguments["subject_code"]
            
            if arguments.get("search_name"):
                conditions.append("UPPER(subject_name) LIKE UPPER(:search_name)")
                params["search_name"] = f"%{arguments['search_name']}%"
            
            where_clause = " WHERE " + " AND ".join(conditions) if conditions else ""
            query = f"SELECT * FROM subjects{where_clause} ORDER BY subject_code"
            
            results = await execute_query(query, params if params else None)
            return [TextContent(
                type="text",
                text=f"Found {len(results)} subject(s):\n\n{format_results(results)}"
            )]
        
        elif name == "get_classes":
            conditions = []
            params = {}
            
            if arguments.get("class_id"):
                conditions.append("c.class_id = :class_id")
                params["class_id"] = arguments["class_id"]
            
            if arguments.get("teacher_id"):
                conditions.append("c.teacher_id = :teacher_id")
                params["teacher_id"] = arguments["teacher_id"]
            
            if arguments.get("subject_id"):
                conditions.append("c.subject_id = :subject_id")
                params["subject_id"] = arguments["subject_id"]
            
            if arguments.get("academic_year"):
                conditions.append("c.academic_year = :academic_year")
                params["academic_year"] = arguments["academic_year"]
            
            if arguments.get("semester"):
                conditions.append("c.semester = :semester")
                params["semester"] = arguments["semester"]
            
            where_clause = " WHERE " + " AND ".join(conditions) if conditions else ""
            query = f"""
                SELECT 
                    c.class_id,
                    c.class_name,
                    c.academic_year,
                    c.semester,
                    c.room,
                    c.max_students,
                    c.teacher_id,
                    t.first_name || ' ' || t.last_name AS teacher_name,
                    c.subject_id,
                    s.subject_code,
                    s.subject_name,
                    s.credits
                FROM classes c
                LEFT JOIN teachers t ON c.teacher_id = t.teacher_id
                LEFT JOIN subjects s ON c.subject_id = s.subject_id
                {where_clause}
                ORDER BY c.academic_year DESC, c.semester, c.class_name
            """
            
            results = await execute_query(query, params if params else None)
            return [TextContent(
                type="text",
                text=f"Found {len(results)} class(es):\n\n{format_results(results)}"
            )]
        
        elif name == "get_enrollments":
            conditions = []
            params = {}
            
            if arguments.get("enrollment_id"):
                conditions.append("e.enrollment_id = :enrollment_id")
                params["enrollment_id"] = arguments["enrollment_id"]
            
            if arguments.get("student_id"):
                conditions.append("e.student_id = :student_id")
                params["student_id"] = arguments["student_id"]
            
            if arguments.get("class_id"):
                conditions.append("e.class_id = :class_id")
                params["class_id"] = arguments["class_id"]
            
            where_clause = " WHERE " + " AND ".join(conditions) if conditions else ""
            query = f"""
                SELECT 
                    e.enrollment_id,
                    e.student_id,
                    s.first_name || ' ' || s.last_name AS student_name,
                    e.class_id,
                    c.class_name,
                    e.enrollment_date,
                    e.final_grade
                FROM enrollments e
                LEFT JOIN students s ON e.student_id = s.student_id
                LEFT JOIN classes c ON e.class_id = c.class_id
                {where_clause}
                ORDER BY e.enrollment_date DESC
            """
            
            results = await execute_query(query, params if params else None)
            return [TextContent(
                type="text",
                text=f"Found {len(results)} enrollment(s):\n\n{format_results(results)}"
            )]
        
        elif name == "get_lessons":
            conditions = []
            params = {}
            
            if arguments.get("lesson_id"):
                conditions.append("l.lesson_id = :lesson_id")
                params["lesson_id"] = arguments["lesson_id"]
            
            if arguments.get("class_id"):
                conditions.append("l.class_id = :class_id")
                params["class_id"] = arguments["class_id"]
            
            if arguments.get("start_date"):
                conditions.append("l.lesson_date >= TO_DATE(:start_date, 'YYYY-MM-DD')")
                params["start_date"] = arguments["start_date"]
            
            if arguments.get("end_date"):
                conditions.append("l.lesson_date <= TO_DATE(:end_date, 'YYYY-MM-DD')")
                params["end_date"] = arguments["end_date"]
            
            where_clause = " WHERE " + " AND ".join(conditions) if conditions else ""
            query = f"""
                SELECT 
                    l.lesson_id,
                    l.class_id,
                    c.class_name,
                    l.lesson_date,
                    l.start_time,
                    l.end_time,
                    l.room,
                    l.topic
                FROM lessons l
                LEFT JOIN classes c ON l.class_id = c.class_id
                {where_clause}
                ORDER BY l.lesson_date, l.start_time
            """
            
            results = await execute_query(query, params if params else None)
            return [TextContent(
                type="text",
                text=f"Found {len(results)} lesson(s):\n\n{format_results(results)}"
            )]
        
        elif name == "get_student_schedule":
            student_id = arguments.get("student_id")
            if not student_id:
                return [TextContent(
                    type="text",
                    text="Error: student_id is required"
                )]
            
            conditions = ["s.student_id = :student_id"]
            params = {"student_id": student_id}
            
            if arguments.get("start_date"):
                conditions.append("l.lesson_date >= TO_DATE(:start_date, 'YYYY-MM-DD')")
                params["start_date"] = arguments["start_date"]
            
            if arguments.get("end_date"):
                conditions.append("l.lesson_date <= TO_DATE(:end_date, 'YYYY-MM-DD')")
                params["end_date"] = arguments["end_date"]
            
            where_clause = " WHERE " + " AND ".join(conditions)
            
            # Try to use the view first, fallback to manual query
            try:
                query = f"""
                    SELECT * FROM vw_student_schedule
                    {where_clause}
                """
                results = await execute_query(query, params)
            except:
                # Fallback to manual query if view doesn't exist
                query = f"""
                    SELECT 
                        s.student_id,
                        s.first_name || ' ' || s.last_name AS student_name,
                        c.class_name,
                        sub.subject_name,
                        t.first_name || ' ' || t.last_name AS teacher_name,
                        l.lesson_date,
                        l.start_time,
                        l.end_time,
                        l.room,
                        l.topic
                    FROM students s
                    JOIN enrollments e ON s.student_id = e.student_id
                    JOIN classes c ON e.class_id = c.class_id
                    JOIN subjects sub ON c.subject_id = sub.subject_id
                    LEFT JOIN teachers t ON c.teacher_id = t.teacher_id
                    LEFT JOIN lessons l ON c.class_id = l.class_id
                    {where_clause}
                    ORDER BY l.lesson_date, l.start_time
                """
                results = await execute_query(query, params)
            
            return [TextContent(
                type="text",
                text=f"Student Schedule:\n\n{format_results(results)}"
            )]
        
        else:
            return [TextContent(
                type="text",
                text=f"Unknown tool: {name}"
            )]
    
    except Exception as e:
        return [TextContent(
            type="text",
            text=f"Error executing tool '{name}': {str(e)}"
        )]


def format_results(results: list[dict]) -> str:
    """Format query results as a readable string"""
    if not results:
        return "No results found."
    
    if len(results) == 1:
        result = results[0]
        lines = []
        for key, value in result.items():
            lines.append(f"{key}: {value}")
        return "\n".join(lines)
    
    # Multiple results - format as table
    lines = []
    for i, result in enumerate(results, 1):
        lines.append(f"\n--- Result {i} ---")
        for key, value in result.items():
            lines.append(f"  {key}: {value}")
    
    return "\n".join(lines)


async def main():
    """Main entry point"""
    # Validate configuration
    if not DB_CONFIG["user"] or not DB_CONFIG["password"]:
        print("Error: ORACLE_USER and ORACLE_PASSWORD must be set in environment variables or .env file", file=sys.stderr)
        sys.exit(1)
    
    # Test database connection
    try:
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, _get_connection_pool)
        print("Database connection pool created successfully", file=sys.stderr)
    except Exception as e:
        print(f"Error: Failed to connect to database: {str(e)}", file=sys.stderr)
        print("Please check your database configuration in .env file", file=sys.stderr)
        sys.exit(1)
    
    # Run the server
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())

