import subprocess
import os
import shutil
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# --- STEP 1: ENABLE CORS ---
# This allows your Flutter Web app (running on a different port)
# to trigger the download without being blocked by the browser.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Permits all origins (fine for local dev/teaching)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Root route to check if server is alive
@app.get("/")
async def root():
    return {"message": "Database Backup Server is Running"}


# --- STEP 2: THE BACKUP ROUTE ---
@app.get("/download-student-backup")
async def backup_student_db():
    # 1. Automatically find the mongodump tool path (Works on Mac & Windows)
    dump_tool = shutil.which("mongodump")

    if not dump_tool:
        raise HTTPException(
            status_code=500,
            detail="mongodump not found. Ensure MongoDB Database Tools are installed and in your PATH."
        )

    # 2. Define the filename and absolute path
    backup_filename = "student_backup.gz"
    full_path = os.path.join(os.getcwd(), backup_filename)

    # Clean up any existing old backup file before starting
    if os.path.exists(full_path):
        os.remove(full_path)

    try:
        # 3. Build the command
        # --db: specific database name
        # --archive: bundles everything into one file
        # --gzip: compresses the data
        command = [
            dump_tool,
            "--db", "student",
            f"--archive={full_path}",
            "--gzip"
        ]

        # 4. Execute the system command
        # check=True ensures an exception is raised if the command fails
        subprocess.run(command, check=True)

        # 5. Serve the file to the Flutter app/Browser
        if os.path.exists(full_path):
            return FileResponse(
                path=full_path,
                filename="student_backup.gz",
                media_type="application/gzip"
            )
        else:
            raise HTTPException(
                status_code=500,
                detail="Backup file was not created."
            )

    except subprocess.CalledProcessError as e:
        raise HTTPException(
            status_code=500,
            detail=f"Mongodump internal error: {str(e)}"
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Server error: {str(e)}"
        )