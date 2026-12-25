# Potluck
A simple Django website for organizing multiple potlucks and signing up to bring dishes.

## Windows setup (Command Prompt)
Run from the folder containing manage.py:

    py -m venv venv
    venv\Scripts\activate
    python -m pip install -r requirements.txt
    python manage.py migrate
    python manage.py runserver

Dashboard: http://127.0.0.1:8000/
Login: http://127.0.0.1:8000/login/
Bring Dish: http://127.0.0.1:8000/signup/

## Administrator
The included local demo database has an administrator account:

- Username: admin
- Password: admin

Log in using the regular Log In page. On the dashboard, an administrator can add or delete potlucks and select Manage Users to add or remove registered accounts from each event. Administrators have access to every event. On each potluck menu, an administrator can edit or delete any dish. Deleting a potluck deletes its dishes, after confirmation.

If starting from a fresh GitHub checkout or retaining your own database, run migrations and, if you do not already have an administrator, run:

    python manage.py createsuperuser --username admin

Enter a password when prompted. For local coursework only, Django may ask you to confirm bypassing the weak-password warning for the demo password.

The included credentials are for local demonstration only. Change them before deployment with `python manage.py changepassword admin`. Do not publish the demo database. Production deployment and public sharing are not configured.

## User accounts
Create an account and ask an administrator to add it to a potluck. Log in and view assigned events on the dashboard. Choose Bring Dish, pick an assigned potluck, enter a dish, and submit. Users can edit and delete their own dishes only in assigned events. Visitors cannot view private menus. Removing an account revokes access but keeps its submitted dishes for the administrator to manage.

If upgrading an existing copy with data, back up your db.sqlite3 and keep it in place rather than replacing it with the included demo database. Run `python manage.py migrate`. Existing potlucks and dishes remain in the database. The membership migration starts with no assigned members, so administrators must explicitly add existing accounts to each event. Only administrators can manage older dishes without an owner.

## Tests
Run `python manage.py test` to test the application.
