Nicole McMenamin
L00188561

This Java management system efficiently handles holiday data using a Holiday class and a menu driven interface. Users can interact with the system through a switch-case menu, which provides several functionalities:

Key Features:
View All Holidays: Displays all holiday entries read from a text file.
Filter by Price Range: Allows users to input minimum and maximum prices to view holidays within that specific range.
Retrieve Cheapest Holiday: Identifies and presents the holiday with the lowest price.
Remove Holiday: Facilitates the deletion of a holiday entry using its primary key.
Update Holiday Details: Enables users to modify existing holiday information, with the option to leave certain aspects unchanged.
All these operations efficiently utilise a for loop in conjunction with an ArrayList to retrieve and update data.

Data Handling and Persistence:
The system employs standard Java File loader, FileWriter, and PrintWriter classes for data persistence, chosen over serialization for better text readability. The program saves all changes only when the user explicitly exits the program by selecting option 0. This approach minimises the risk of saving incorrect data, allowing users to correct accidental modifications or deletions by simply stopping the program before saving. 

Addressing File Reading Challenges:
One significant challenge encountered was reading the text file due to the default space delimiter used by the Scanner class, while the data was comma-separated. This was resolved by implementing a custom delimiter that recognises commas (,), carriage returns (\r), and newlines (\n). Additionally, the file loading process is handled within a try catch block to ensure program compilation and error handling.

Future Enhancements:
A key improvement for future development would be to incorporate an option to add new holidays, as the current system only allows for modification or removal of existing entries.

The program successfully meets all specified requirements, including comprehensive validation and error handling, and has been thoroughly tested.
View all holidays ✔ 
Filter by price range ✔ 
Show cheapest holiday ✔ 
Remove holiday ✔ 
Update holiday ✔