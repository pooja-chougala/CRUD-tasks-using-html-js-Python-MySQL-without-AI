# Project Flow

1. Start MySQL and run the FastAPI application.
2. The browser requests the home page; FastAPI serves the user management interface and its static files.
3. The page loads the user list from the API and displays the records.
4. The user chooses an action:
   - **Create:** Submit the form; the API validates the data, saves the new user in MySQL, and returns the result.
   - **Read:** Request the user list; the API retrieves records from MySQL and returns them for display.
   - **Update:** Select a user to edit and submit changes; the API updates that record in MySQL and returns the result.
   - **Delete:** Confirm removal; the API deletes the selected record from MySQL.
5. After a successful create, update, or delete, the page refreshes the user list and displays a status message.
6. If a request fails, the page displays an error message.
