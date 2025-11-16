# Escribing - Stylish Django Authentication App ✍️

A modern, beautiful Django authentication application with comprehensive user management features.

## Features

### 🔐 Authentication
- **User Registration** - Create new accounts with email and username
- **Login/Logout** - Secure authentication with "Remember Me" functionality
- **Password Recovery** - Complete password reset flow via email
- **Session Management** - Configurable session expiry based on "Remember Me" option

### 👤 User Profile
The custom user model includes:
- **Core Fields**: Email (login), Username, Password
- **Personal Info**: First Name, Last Name, Birth Date, Phone Number
- **Location**: Country
- **Preferences**: Language selection
- **Profile**: Avatar upload, Bio
- **Metadata**: Date joined, Last login

### 🎨 Modern Design
- Beautiful gradient backgrounds
- Responsive layout for all devices
- Clean, modern UI with smooth animations
- Professional color scheme
- Toast notifications for user feedback
- Card-based layouts

## Installation

1. **Install Dependencies**
   ```bash
   pip install django pillow
   ```

2. **Run Migrations** (Already done)
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

3. **Create Superuser**
   ```bash
   python manage.py createsuperuser
   ```

4. **Run Development Server**
   ```bash
   python manage.py runserver
   ```

5. **Access the Application**
   - Home: http://127.0.0.1:8000/
   - Login: http://127.0.0.1:8000/accounts/login/
   - Register: http://127.0.0.1:8000/accounts/register/
   - Admin: http://127.0.0.1:8000/admin/

## Project Structure

```
Escribing/
├── accounts/                   # Authentication app
│   ├── migrations/
│   ├── admin.py               # Custom user admin
│   ├── forms.py               # Authentication forms
│   ├── models.py              # Custom user model
│   ├── urls.py                # App URLs
│   └── views.py               # Authentication views
├── escribing_project/         # Project settings
│   ├── settings.py            # Django settings
│   └── urls.py                # Main URL configuration
├── templates/                 # HTML templates
│   ├── base.html             # Base template
│   └── accounts/             # Auth templates
│       ├── home.html
│       ├── login.html
│       ├── register.html
│       ├── profile.html
│       ├── profile_edit.html
│       ├── password_reset.html
│       ├── password_reset_done.html
│       ├── password_reset_confirm.html
│       └── password_reset_complete.html
├── static/                    # Static files
│   └── css/
│       └── style.css         # Main stylesheet
└── media/                     # User uploads (avatars)
```

## Custom User Model

The `CustomUser` model extends Django's `AbstractBaseUser` and includes:

```python
# Core authentication
- email (unique, used for login)
- username (unique)
- password

# Profile information
- first_name
- last_name
- birth_date
- country
- language
- profile_avatar (image upload)
- bio
- phone_number

# Account status
- is_active
- is_staff
- date_joined
- last_login
```

## Email Configuration

Currently configured for development with console email backend. Password reset emails will be printed to the console.

To use real email in production, update `settings.py`:

```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'your-email@gmail.com'
EMAIL_HOST_PASSWORD = 'your-app-password'
```

## URLs

- `/` - Home page
- `/accounts/login/` - Login page
- `/accounts/register/` - Registration page
- `/accounts/logout/` - Logout
- `/accounts/profile/` - User profile (requires login)
- `/accounts/profile/edit/` - Edit profile (requires login)
- `/accounts/password-reset/` - Request password reset
- `/accounts/password-reset/done/` - Password reset email sent
- `/accounts/password-reset-confirm/<uidb64>/<token>/` - Set new password
- `/accounts/password-reset-complete/` - Password reset complete
- `/admin/` - Django admin panel

## Features in Detail

### Remember Me Functionality
- When checked during login/registration: Session lasts 2 weeks
- When unchecked: Session expires when browser closes

### Profile Management
- Users can update all profile fields
- Avatar upload with image preview
- Language selection from predefined options
- All fields except email, username, and password are optional

### Admin Panel
- Custom admin interface for user management
- Filter users by status, country, language
- Search by email, username, name
- Organized fieldsets for easy editing

## Security Features
- Password hashing with Django's built-in system
- CSRF protection on all forms
- Password validation (minimum length, complexity)
- Secure password reset with time-limited tokens
- Email-based authentication

## Customization

### Colors
Edit `static/css/style.css` and modify the CSS variables:
```css
:root {
    --primary-color: #6366f1;
    --secondary-color: #ec4899;
    /* ... more colors */
}
```

### Language Options
Edit `accounts/forms.py` in the `UserProfileForm` class to add more languages.

### Additional Fields
Add fields to the `CustomUser` model in `accounts/models.py` and create migrations.

## Technologies Used
- Django 5.1.7
- Python 3.x
- HTML5
- CSS3 (with modern features like Grid, Flexbox, CSS Variables)
- Pillow (for image handling)

## License
This project is open source and available for educational purposes.

## Support
For issues or questions, please refer to the Django documentation or create an issue in the repository.

