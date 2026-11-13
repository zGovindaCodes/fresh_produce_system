# fresh_produce_system
UG-CSE3101 - Project: Django Application

Hey guys. You will need to create your own .env file in project root and add your database connections


In the root directory (fresh_produce_system/), create a file named .env and add the following:

# Django Configuration
SECRET_KEY=*replace-with-your-own-secret-key*
DEBUG=True

# PostgreSQL Database Configuration
DB_ENGINE=django.db.backends.postgresql
DB_NAME=fresh_produce_db
DB_USER=fresh_produce_user
DB_PASSWORD=*your_database_password*
DB_HOST=localhost
DB_PORT=5432

Replace DB_USER, DB_PASSWORD, DB_NAME, DB_HOST, and DB_PORT with your own PostgreSQL connection details.

**Run database migrations**

python manage.py migrate

**Start the development server**

python manage.py runserver

Important Notes

Do not commit or push your .env file to GitHub.

Make sure .env is included in your .gitignore file.

Each teammate should use their own local database credentials.

The variable names must match those used in the project's Django settings.py file
