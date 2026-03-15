import csv
import os

USERS_FILE = "users.csv"


def ensure_csv_header(file_name, header):
    has_content = False
    try:
        with open(file_name, "r", newline="") as f:
            has_content = bool(f.read(1))
    except FileNotFoundError:
        has_content = False

    if not has_content:
        with open(file_name, "a", newline="") as f:
            csv.writer(f).writerow(header)


def show_file_if_exists(file_name):
    try:
        with open(file_name, "r", newline="") as f:
            print(f.read())
    except FileNotFoundError:
        print("File not found.")


def username_exists(username, file_name):
    try:
        with open(file_name,"r", newline="") as file:
            reader= csv.reader(file)
            next(reader, None)
            for row in reader:
                if row and row[0].strip().lower() == username.strip().lower():
                    return True
        return False
    except FileNotFoundError:
        return False


def get_next_task_id(task_file):
    try:
       with open(task_file, "r", newline="") as f:
           r = csv.reader(f)
           next(r, None)
           max_id = 0
           for row in r:
               if row and row[0].isdigit():
                   max_id = max(max_id, int(row[0]))
           return max_id + 1
    except FileNotFoundError:
       return 1
   


def mark_task_completed(task_file, task_id):
    updated = False
    rows = []

    with open(task_file, "r", newline="") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        if header:
            rows.append(header)

        for row in reader:
            if row and row[0] == task_id:
                if len(row) >= 3:
                    row[2] = "y"
                updated = True
            rows.append(row)

    with open(task_file, "w", newline="") as f:
        csv.writer(f).writerows(rows)

    return updated


def delete_task(task_file, task_id):
    deleted = False
    rows = []

    with open(task_file, "r", newline="") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        if header:
            rows.append(header)

        for row in reader:
            if row and row[0] == task_id:
                deleted = True
                continue
            rows.append(row)

    with open(task_file, "w", newline="") as f:
        csv.writer(f).writerows(rows)

    return deleted


def task_menu(username):
    task_file = f"tasks_{username}.csv"
    ensure_csv_header(task_file, ["id", "task", "completed?(y/n)"])
    next_id = get_next_task_id(task_file)

    while True:
        action = input("Type the following:\n" \
        "a) add     to add task\n" \
        "b) view    to view task (You may need to scroll up to view your task, and make sure you have some tasks added first)\n" \
        "c) complete    to complete task\n" \
        "d) delete    to delete task\n" \
        "e) logout    to logout of user csv\n" \
        "f) returnpw    to return password: ").strip().lower()

        if action == "logout":
            print("Logging out...\n")
            break

        elif action == "view":
            show_file_if_exists(task_file)

        elif action == "add":
            while True:
                todotask = input("Input the task (or type quit): ").strip()
                if todotask.lower() == "quit":
                    break
                with open(task_file, "a", newline="") as f:
                    csv.writer(f).writerow([next_id, todotask, "n"])
                next_id += 1
            print()

        elif action == "complete":
            task_id = input("Enter the task ID to mark completed (or type quit): ").strip()
            if task_id.lower() == "quit":
                continue
            if not task_id.isdigit():
                print("Please enter a valid numeric ID.\n")
                continue

            if mark_task_completed(task_file, task_id):
                print("Task marked as completed \n")
            else:
                print("Task ID not found.\n")

        elif action == "delete":
            task_id = input("Enter the task ID to delete. If you do not know task ID, quit first and then view your tasks (or type quit): ").strip()
            if task_id.lower() == "quit":
                continue
            if not task_id.isdigit():
                print("Please enter a valid numeric ID.\n")
                continue

            if delete_task(task_file, task_id):
                print("Task deleted \n")
            else:
                print("Task ID not found.\n")

        elif action == "returnpw":
          try:
            with open(USERS_FILE, "r", newline="") as file:
                reader = csv.reader(file)
                next(reader, None)
                for row in reader:
                    if row and row[0].strip().lower() == username.strip().lower():
                        #print("password is " + row[1])
                        print("password for " + row[0] + " is " + row[2].replace("123",""))
            return False

          except FileNotFoundError:
              return False               

        else:
            print("Unknown command. Input correct choices\n")


def main():
    ensure_csv_header(USERS_FILE, ["username", "password", "passwordhash"])

    while True:
        choice = input("Type NEW (create user) / LOGIN (existing user) / quit: ").strip().lower()

        if choice == "quit":
            break

        if choice == "new":
            username = input("Enter new username: ").strip().lower()
            if username == "quit":
                continue

            if username_exists(username, USERS_FILE):
                print("Username already exists in users.csv\n")
                continue

            password = input("Enter password: ")
            hash_password = password + "123"

            with open(USERS_FILE, "a", newline="") as f:
                csv.writer(f).writerow([username, password, hash_password])

            print("User saved.\n")
            task_menu(username)

        elif choice == "login":
            username = input("Enter username to login: ").strip().lower()
            if username == "quit":
                continue

            if not username_exists(username, USERS_FILE):
                print("That username does not exist. Create it first.\n")
                continue

            task_menu(username)

        else:
            print("Unknown option.\n")



main()