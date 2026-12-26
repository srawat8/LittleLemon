Little Lemon - Django restaurant APIs

API paths for peer testing (run the development server at http://127.0.0.1:8000):

POST /auth/users/                 Register an account (Djoser)
GET  /auth/users/me/              Get the signed-in user's account details
PATCH /auth/users/me/             Update the signed-in user's account details
POST /auth/users/set_password/    Change password (current_password, new_password)
POST /auth/token/login/           Sign in and receive an auth_token
POST /auth/token/logout/          Sign out and invalidate the current token
GET  /web/session/                Check browser session sign-in
POST /web/login/                  Sign in to the website (CSRF-protected session)
POST /web/logout/                 Sign out of the website session
POST /api/registration/          Create an account and receive an API token
POST /api/token-auth/            Sign in with username and password to receive a token
GET  /api/menu-items/            List menu items (public)
POST /api/menu-items/            Create a menu item (staff account required)
GET  /api/menu-items/{id}/       Retrieve a menu item (public)
PUT/PATCH/DELETE /api/menu-items/{id}/  Change or delete a menu item (staff required)
GET  /api/bookings/              List the signed-in user's bookings
POST /api/bookings/              Create a booking (token required)
GET  /api/bookings/{id}/         Retrieve the signed-in user's booking
PUT/PATCH/DELETE /api/bookings/{id}/ Change or delete the signed-in user's booking

For Djoser token endpoints, send the `auth_token` returned by login as:
Authorization: Token <auth_token>

The legacy `/api/` registration/login endpoints return `token`. Send that value as:
Authorization: Token <token>

The website's booking form uses a Django session cookie with CSRF protection.
The token endpoints remain available for API clients such as Insomnia.

Booking JSON example:
{"name":"Alex","no_of_guests":2,"booking_date":"2030-06-20T19:00:00Z"}

Menu item JSON example:
{"title":"Greek salad","price":"12.50","inventory":20}

Setup:
1. Install the pinned Python dependencies: python -m pip install -r requirements.lock.txt
2. In PowerShell, set a private key and enable debug mode for local development
   (run these in the same terminal you use for Django commands):
   `$env:DJANGO_SECRET_KEY = (& .\venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(50))")`
   `$env:DJANGO_DEBUG = "True"`
   For a public deployment, set `DJANGO_DEBUG=False` and provide a stable,
   strong `DJANGO_SECRET_KEY` through your hosting provider's secret settings.
   HTTPS redirects and secure session/CSRF cookies are enabled when debug is off;
   HSTS defaults to one hour. Increase `DJANGO_SECURE_HSTS_SECONDS` only after
   confirming HTTPS works for the deployment. If TLS terminates at a trusted
   reverse proxy, set `DJANGO_USE_X_FORWARDED_PROTO=True` only when that proxy
   removes incoming forwarded-protocol headers and supplies its own.
3. Use SQLite by default, or create the MySQL database with `CREATE DATABASE LittleLemon;`
   and configure MySQL environment variables before migrating:
   DB_ENGINE=mysql
   MYSQL_DATABASE=LittleLemon
   MYSQL_USER=root
   MYSQL_PASSWORD=<your-local-password>
   MYSQL_HOST=127.0.0.1
   MYSQL_PORT=3306
4. Run: python littlelemon/manage.py migrate
5. Create an admin user (needed to change menu items): python littlelemon/manage.py createsuperuser
6. For a production-style local WSGI run on Windows, collect static files and
   start Waitress from the Django project directory:
   `python littlelemon/manage.py collectstatic --noinput`
   `..\venv\Scripts\waitress-serve.exe --listen=127.0.0.1:8000 littlelemon.wsgi:application`
   `STATIC_ROOT` is `littlelemon/staticfiles/`; WhiteNoise serves collected
   production assets from there. In local development with `DJANGO_DEBUG=True`,
   WhiteNoise reads static files directly from the configured static directories.
7. For development only, run: python littlelemon/manage.py runserver

The homepage is at /, the full menu is at /menu/, and the reservation page is
at /book/. On the reservation page, create an account and sign in; the reservation
form stays hidden until sign-in succeeds. Add menu items through /admin/; the menu
page loads and lists all saved items from /api/menu-items/. The page uses the existing
static/css/style.css and static/img assets.

