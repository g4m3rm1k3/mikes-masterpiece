# main.py

# 1. Import the FastAPI class from the 'fastapi' library
from fastapi import FastAPI, Body
from fastapi.staticfiles import StaticFiles

# --- NEW IMPORTS ---
# 'pathlib' for modern, OS-agnostic path handling
from pathlib import Path
# 'datetime' to read file timestamps
from datetime import datetime
# --- END NEW IMPORTS ---

# 2. This is our "configuration".
#   By storing this as a global constant, we can
#   easily add/remove allowed types in one place
UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = [".cam", ".nc", ".proj"]


# 2. Create an "instance" of the FastAPI class.
#   This 'app' vairable is the main-level object that
#   will handle all our API logic.
app = FastAPI()

# 10. A global dictionary to track "locks".
#   This is stored in MEMORY.
checked_out_files = {}

# 3. This is a "decorator"
#   @app.get("/") tells FastAPI:
#   "when a client sends an HTTP GET reqeust ot the root URL ('/')",
#   call the function directly below this line


# @app.get("/")
# async def read_root():
#     # 4. This is the content we will send back
#     #   FastAPI is smart: it wil see we returned a Python dictionary
#     #   and automatically convert it to JSON format for the repsonse.
#     return {"message": "Hello World"}

# This route "catches" any GET request to /hello/SOMETHING


@app.get("/hello/{name}")
async def say_hello(name: str, age: int = None):
    # The 'name' variable in the path is passed as an
    # argument to the function.
    # The 'name: str' type hint is good practice,
    # though path parameters are always strings by default
    message = f"Hello {name}"
    if age is not None:
        message += f", you are {age} years old"
    return {"message": message}

# This route expects an INTEGER in the path


@app.get("/square/{number}")
async def get_square(number: int):
    # Because we use the 'int' type hint, FastAPI will
    # automatically validate adn convert the path string
    # into an integer.
    return {"input": number, "result": number * number}

# @app.post tells FastAPI his handles POST request


@app.post("/data")
async def create_data(
    # This tells the FastAPI to expect a dictionary
    # from the request BODY.
    data: dict = Body(...)
):
    # For now, just send back the data we received
    return {"recieved_data": data}

# 6. This is the new API endpoint to list our files.


@app.get("/files")
async def get_file_list(extension: str = None):
    """
    Get a list of all managed files, with optional
    filtering by extension (e.g., ?extension=.cam)
    """

    # Get all files with thier metadata
    all_files = list_managed_files("data/files")

    # If the user provided the 'extension' query param...
    if extension:
        # We build a new list using list comprehension
        filtered_files = [
            file_info for file_info in all_files
            if file_info['name'].lower().endswith(extension.lower())
        ]
        # Return the filtered list
        return {"files": filtered_files}

    # Otherwise, return all files
    return {"files": all_files}

# This endpoint simulates "checking out" a file


@app.post("/checkout/{filename}")
async def checkout_file(filename: str):

    # Check if the file is *already* in our dict
    if filename in checked_out_files:
        # If so, return an error
        return {
            "error": "File is already checked out",
            "user": checked_out_files[filename]
        }

    # If not, "lock", it (we'll hardcode 'user1' for demo)
    checked_out_files[filename] = "user1"
    return {"message": f"{filename} checked out by user1"}

# This endpoint lets us see what's locked


@app.get("/checkout/status")
async def get_checkout_status():
    return checked_out_files


# --- Helper functions below ---

# 3. This helper function checks if a filename is allowed


def is_allowed_file(filename: str) -> bool:
    """Checks if a filename has one of the allowed extensions
    """
    # 1. We use .lower() to make the check case-insensitive
    # 2. .endswith() can check against a tuple of suffixes.
    return filename.lower().endswith(tuple(ALLOWED_EXTENSIONS))

# 4. This function lists files in our managed directory


def list_managed_files(directory: str) -> list[dict]:
    """
    Lists all allowed files with thier metadata
    in the given directory
    Returns a simple list of dictonaries
    """

    # Create a Path object from the string
    managed_dir = Path(directory)

    # This will hold our list of filenames
    file_list = []

    # .iterdir() loops over all the entities (files and folders)
    for p in managed_dir.iterdir():
        # We only want files, not sub-directories
        if p.is_file() and is_allowed_file(p.name):

            # Get the file's metadata
            stat_info = p.stat()

            # Convert modification timestamp to a standard string
            mod_time_str = datetime.fromtimestamp(
                stat_info.st_mtime).isoformat()

            # Create a dictionary for this file
            file_info = {
                "name": p.name,
                "path": str(p),  # Convert Path object to string
                "size_bytes": stat_info.st_size,
                "last_modified": mod_time_str
            }
            # If it's a file and allowed, add its name
            file_list.append(file_info)

    return file_list


# 5. This special block only runs when you execute
#   'python main.py'
#   It will not run when 'uvicorn' imports the file

# Mount static files - this must be LAST so it doesn't override API routes
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")

if __name__ == "__main__":
    print("---Testing list_managed_files---")
    files = list_managed_files("data/files")
    print(files)
    print("----------------------------------")
