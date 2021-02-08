import csv
from core.srv.db.mongodb import engine
from core.auth.models import User
import pandas as pd


def csv_reader(file_obj):
    """
    Read a csv file
    """
    reader = csv.reader(file_obj)
    for row in reader:
        print(row[20])
        for i in row:
            pass

def csv_to_dict(file):
    df = pd.read_csv(file, delimiter='\t')
    users = df.to_dict('records')
    print(users[1])





if __name__ == "__main__":
    csv_path = "users.csv"
    # with open(csv_path, "r") as f_obj:
    #     csv_reader(f_obj)
    csv_to_dict(csv_path)