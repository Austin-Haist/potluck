# Potluck
A simple single-event Django potluck signup website.

## Windows setup (Command Prompt)
Run from the folder containing manage.py:

    py -m venv venv
    venv\Scripts\activate
    python -m pip install -r requirements.txt
    python manage.py migrate
    python manage.py runserver

Home: http://127.0.0.1:8000/
Signup: http://127.0.0.1:8000/signup/

Submit a dish and the home page will display it. Use `python manage.py test` to run tests. To manage entries through Django admin, run `python manage.py createsuperuser` and visit /admin/.

Local development only; production deployment and public sharing are not configured.
"# potluck" 
