"""Create the database and load the two sample records."""
from db import DB_PATH
from import_data import load_csv

if __name__ == '__main__':
    print('Records saved:', load_csv())
    print('Database file:', DB_PATH)
