// app.js - Client-side behavoir

/**
 * Load file ilst from the API and displays it
 * This is an async function because fetch returns a Promise
 * We need to wait for the server response
 */
async function loadFiles() {
  try {
    // fetch() makes an HTTP GET request to /files endpoint
    // Returns a Promise that resolves when response headers arrive
    const response = await fetch("/files");
    // await pauses execution until promise resolves
    // Without await, response would be a Promise object, not the actual response

    // Check if request succeeded (status 200-299)
    if (!response.ok) {
      // response.ok is false for 404, 500, etc.
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    // Parse JSON body from response
    // resopnse.json() also returns a Promise (parsing takes time)
    const data = await response.json();
    // data is now a JavaScript object: {files:[...]}

    // Log to console so we can inspect the dasta structure
    console.log("Files loaded:", data);

    //========== NEW CODE STARST HERE ================

    // Get the container where we'll dispaly files
    // getElementById returns the element with that id, or null if not found
    const container = document.getElementById("file-list");

    // Clear any existing content (in case we're reloading)
    container.innerHTML = "";
    // innerHTML set the HTML content inside an element
    // Setting it to '' removes all child elements

    // Check if we have any files
    if (data.files.length === 0) {
      // No files to display
      container.innerHTML =
        "<p>No files found. UPload some files to get started</p>";
      return; // Exit function early
    }

    // Loop through each file in the array
    data.files.forEach((file) => {
      // forEach calls this function once for each array element
      // 'file' is the current element (one file object)

      // Create a div element in memory (not in DOM yet)
      const fileDiv = document.createElement("div");
      // createElement creates a new element of specified type

      // Set the text content of the div to the filename
      fileDiv.textContent = file.name;

      // textContent sets/gets the text inside an element
      // Automatically escapse HTML (safe from XSS attacks)

      // Add the div to the container in the DOM
      container.appendChild(fileDiv);
      console.log(container);
      // appendChild adds elements as the last child
      // NOW its's visible on the page
    });

    // For now, just log it - next step we'll display it
  } catch (error) {
    // Catches network errors, HTTP errors we threw, JSON parse errors
    console.error("Failed to load files: ", error);
  }
}

// TEST: Call loadFiles manually to se if it works
// Later we'll call it automatically when page loads
// loadFiles();
// Listen for DOMContentLoaded event
// This fires when HTML is fully parsed and DOM tree is built
// Doesn't wait for images/stylsheets to finish loading
window.addEventListener("DOMContentLoaded", () => {
  // Arrow function syntax: ()=> {...} is shorthand for function(){...}
  console.log("DOM loaded, fetching files...");
  loadFiles();
  // Call our async function when DOM is ready
});
