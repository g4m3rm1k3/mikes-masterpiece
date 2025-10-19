# main.py

# 1. Import the FastAPI class from the 'fastapi' library
from fastapi import FastAPI, Body

# --- NEW IMPORTS ---
# 'pathlib' for modern, OS-agnostic path handling
from pathlib import Path
# 'datetime' to read file timestamps
from datetime import datetime
# --- END NEW IMPORTS ---

# 2. This is our "configuration".
#   By storing this as a global constant, we can
#   easily add/remove allowed types in one place
ALLOWED_EXTENSIONS = [".cam", ".nc", ".proj"]


# 2. Create an "instance" of the FastAPI class.
#   This 'app' vairable is the main-level object that
#   will handle all our API logic.
app = FastAPI()

# 3. This is a "decorator"
#   @app.get("/") tells FastAPI:
#   "when a client sends an HTTP GET reqeust ot the root URL ('/')",
#   call the function directly below this line


@app.get("/")
async def read_root():
    # 4. This is the content we will send back
    #   FastAPI is smart: it wil see we returned a Python dictionary
    #   and automatically convert it to JSON format for the repsonse.
    return {"message": "Hello World"}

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
async def get_file_list():
    """
    Get a list of all managed files.
    """
    # Call our helper funciton to get the list
    file_list = list_managed_files("data/files")

    # Return it in a JSON-friendly dictionary
    return {"files": file_list}

# --- Helper functions below ---

# 3. This helper function checks if a filename is allowed


def is_allowed_file(filename: str) -> bool:
    """Checks if a filename has one of the allowed extensions
    """
    # 1. We use .lower() to make the check case-insensitive
    # 2. .endswith() can check against a tuple of suffixes.
    return filename.lower().endswith(tuple(ALLOWED_EXTENSIONS))

# 4. This function lists files in our managed directory


def list_managed_files(directory: str) -> list[str]:
    """
    Lists all allowed files in the given directory
    Returns a simple list of filenames
    """

    # Create a Path object from the string
    managed_dir = Path(directory)

    # This will hold our list of filenames
    file_list = []

    # .iterdir() loops over all the entities (files and folders)
    for p in managed_dir.iterdir():
        # We only want files, not sub-directories
        if p.is_file() and is_allowed_file(p.name):
            # If it's a file and allowed, add its name
            file_list.append(p.name)

    return file_list


# 5. This special block only runs when you execute
#   'python main.py'
#   It will not run when 'uvicorn' imports the file
if __name__ == "__main__":
    print("---Testing list_managed_files---")
    files = list_managed_files("data/files")
    print(files)
    print("----------------------------------")
