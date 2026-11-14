# fresh_produce_system
UG-CSE3101 - Project: Django Application

Hey guys. You will need to create your own .env file in project root and add your database connections


# fresh_produce_system

**UG-CSE3101 – Project: Django Application**

Hey guys! Before running the project, you will need to create your own `.env` file in the project root directory and configure your local PostgreSQL database connection.

## 1. Create a `.env` file

Create a file named `.env` in the root directory and add the following configuration:

```env
# Django Configuration
SECRET_KEY=your-secret-key-here
DEBUG=True

# PostgreSQL Database Configuration
DB_ENGINE=django.db.backends.postgresql
DB_NAME=fresh_produce_db
DB_USER=fresh_produce_user
DB_PASSWORD=your_database_password
DB_HOST=localhost
DB_PORT=5432
```

**Note:** Replace the database credentials with your own PostgreSQL configuration.

## 2. Apply database migrations

Run the following command:

```bash
python manage.py makemigrations
python manage.py migrate
```

## 3. Start the Django development server

```bash
python manage.py runserver
```

## 4. Important Notes

- Never commit your `.env` file to GitHub.
- Make sure `.env` is included in `.gitignore`.
- Each teammate must configure their own local database.
- Ensure PostgreSQL is running before starting Django.
- The environment variable names must match those used in `settings.py`.

