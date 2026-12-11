Current Status:

Currently when running the project it only shows one job in Indiana and Ohio using a basic SQLite database which was used for testing. Users are able to select between states and it will show the correct state's information. Users can select between a list of occupations, but it will only show the data for Software Developers. We need to connect the database files to the main project so that it shows the correct data. The search bar is functional and shows matching occupations in the selection menu. 

Requirements: 

Python
Flask==3.1.2

To run the project:
    
    Clone the repository

    Open your Command prompt and redirect to the folder, then run the following commands:
    
            On Windows:
        > py -3 -m venv .venv
        > .venv\Scripts\activate

            On MacOS:
        $ python3 -m venv .venv
        $ . .venv/bin/activate

    The first command creates the .venv folder within the project, and the second activates it. You only need to create the .venv folder the first time you run it,     but you must activate the .venv folder in each instance of the terminal.

    Install Flask if you have not yet with the following command:

        > pip install Flask

    Run the following command:

        > flask run

    You should see the following:

        Running on http://127.0.0.1:5000

    Ctrl C + Right Click on the link or copy and paste it into your browser's search bar and it should run

    

