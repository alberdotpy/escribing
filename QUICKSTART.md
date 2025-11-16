# Quick Start Guide 🚀

## Get Started in 3 Steps

### 1. Create a Superuser (Admin Account)
```bash
python manage.py createsuperuser
```
Follow the prompts to enter:
- Email address (this will be your login)
- Username
- Password (enter twice)

### 2. Start the Development Server
```bash
python manage.py runserver
```

### 3. Open Your Browser
Visit: **http://127.0.0.1:8000/**

## What You Can Do

### For Regular Users:
1. **Register** - Click "Get Started" or "Sign Up" to create an account
2. **Login** - Use your email and password to sign in
3. **View Profile** - See your profile information
4. **Edit Profile** - Update your personal information, upload an avatar
5. **Reset Password** - Use "Forgot password?" if you forget your password

### For Administrators:
1. Visit **http://127.0.0.1:8000/admin/**
2. Login with your superuser credentials
3. Manage users, view all accounts, and modify user data

## Testing the Features

### Test Registration:
1. Go to http://127.0.0.1:8000/accounts/register/
2. Fill in email, username, and password
3. Check "Remember me" if you want to stay logged in
4. Click "Create Account"

### Test Login:
1. Go to http://127.0.0.1:8000/accounts/login/
2. Enter your email and password
3. Check "Remember me" for extended session
4. Click "Sign In"

### Test Profile:
1. After logging in, you'll be redirected to your profile
2. Click "Edit Profile" to update your information
3. Upload an avatar image
4. Fill in optional fields (country, language, bio, etc.)
5. Click "Save Changes"

### Test Password Reset:
1. Go to http://127.0.0.1:8000/accounts/login/
2. Click "Forgot password?"
3. Enter your email address
4. Check your **console/terminal** for the reset email (it will be printed there)
5. Copy the reset link and paste it in your browser
6. Enter your new password twice
7. Click "Reset Password"

## Important Notes

📧 **Email Configuration**: Currently, password reset emails are printed to the console where you run `python manage.py runserver`. Check there for the reset link!

🔐 **Security**: The default SECRET_KEY is for development only. Change it in production!

📁 **Media Files**: User-uploaded avatars are stored in the `media/avatars/` directory.

🎨 **Customization**: Edit `static/css/style.css` to change colors and styling.

## Troubleshooting

**Problem**: Can't see CSS styling
- **Solution**: Make sure you're accessing http://127.0.0.1:8000/ (not file://)

**Problem**: Password reset link doesn't work
- **Solution**: Check the console/terminal where the server is running for the email content

**Problem**: Can't upload avatar
- **Solution**: Make sure Pillow is installed: `pip install Pillow`

**Problem**: Database errors
- **Solution**: Delete `db.sqlite3` and run `python manage.py migrate` again

## Next Steps

1. ✅ Create your superuser account
2. ✅ Test all authentication features
3. ✅ Customize the styling to match your brand
4. ✅ Configure real email for production
5. ✅ Add more features as needed!

Enjoy your new authentication system! ✍️

