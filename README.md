# Hotel Room Booking System

A complete, production-ready Hotel Room Booking System built with Django 4.2, Bootstrap 5, and SQLite.

## Features

✨ **Core Features**
- User registration and authentication with custom user model
- Room browsing with advanced filtering (category, price, capacity, dates)
- Real-time availability checking
- Secure booking system with confirmation process
- Guest reviews and ratings
- Booking management (view, modify, cancel)
- Admin dashboard with analytics

🛡️ **Security & Admin**
- Django's built-in authentication system
- CSRF protection on all forms
- Custom user model with staff designation
- Comprehensive admin interface with custom actions
- Booking status color-coding and management

🎨 **Frontend**
- Responsive Bootstrap 5 design
- Mobile-first approach
- Custom CSS styling with deep navy and gold theme
- Real-time price calculation
- Interactive star rating system
- Smooth animations and transitions

🗄️ **Database**
- SQLite for development (easily switchable to PostgreSQL)
- Comprehensive models for rooms, bookings, reviews, and contacts
- Automatic booking ID generation
- Availability checking with conflict detection

## Project Structure

```
hotel_booking/
├── hotel_booking/              # Project configuration
│   ├── settings.py            # Django settings
│   ├── urls.py                # Main URL router
│   └── wsgi.py               # WSGI configuration
├── core/                       # Main application
│   ├── models.py              # Room, Booking, Review models
│   ├── views.py               # View classes and functions
│   ├── forms.py               # Booking and search forms
│   ├── urls.py                # Core app URLs
│   ├── admin.py               # Admin configurations
│   └── management/
│       └── commands/
│           └── seed_data.py   # Sample data generator
├── accounts/                   # User authentication
│   ├── models.py              # CustomUser model
│   ├── views.py               # Auth views (login, register, profile)
│   ├── forms.py               # User forms
│   ├── urls.py                # Auth URLs
│   └── admin.py               # User admin
├── templates/                  # Django templates
│   ├── base.html              # Base template
│   ├── core/                  # Core app templates
│   └── accounts/              # Auth templates
├── static/                     # Static files
│   ├── css/style.css          # Custom styles
│   └── js/main.js             # JavaScript functionality
├── media/                      # User uploads
├── manage.py                   # Django management command
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables
└── README.md                   # This file
```

## Installation & Setup

### Prerequisites
- Python 3.11+
- pip (Python package manager)
- Virtual environment (recommended)

### Step 1: Clone the Repository

```bash
cd hotel_booking
```

### Step 2: Create Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment

Edit `.env` file with your settings:
```
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

### Step 5: Run Migrations

```bash
python manage.py makemigrations accounts
python manage.py makemigrations core
python manage.py migrate
```

### Step 6: Create Superuser (Admin)

```bash
python manage.py createsuperuser
```

Then follow the prompts to create an admin account.

### Step 7: Seed Sample Data

```bash
python manage.py seed_data
```

This will create:
- 4 room categories
- 12 sample rooms
- 3 demo users (admin, john, sarah)
- Sample bookings and reviews

### Step 8: Run Development Server

```bash
python manage.py runserver
```

Visit: http://127.0.0.1:8000/

## Default Credentials

### Admin Account
- **Username:** admin
- **Password:** admin123
- **Access:** http://127.0.0.1:8000/admin/

### Demo Users
- **Username:** john | **Password:** john123
- **Username:** sarah | **Password:** sarah123

## Key URLs

### Public Pages
- **Home:** `/`
- **Browse Rooms:** `/rooms/`
- **Room Detail:** `/rooms/<id>/`
- **Contact:** `/contact/`

### Authentication
- **Register:** `/accounts/register/`
- **Login:** `/accounts/login/`
- **Logout:** `/accounts/logout/`
- **Profile:** `/accounts/profile/`
- **Edit Profile:** `/accounts/profile/edit/`

### Booking
- **Book Room:** `/rooms/<id>/book/`
- **Confirm Booking:** `/booking/<id>/confirm/`
- **My Bookings:** `/my-bookings/`
- **Cancel Booking:** `/booking/<id>/cancel/`
- **Add Review:** `/booking/<id>/review/`

### Admin
- **Admin Dashboard:** `/dashboard/`
- **Admin Panel:** `/admin/`

## Models Overview

### CustomUser
Extended user model with:
- phone_number, address, profile_picture
- date_of_birth, is_hotel_staff

### RoomCategory
Room classifications: Standard, Deluxe, Suite, Presidential

### Room
- room_number, category, floor, price_per_night
- capacity, description, amenities, image
- is_available, is_active
- Methods: get_amenities_list(), is_available_for_dates()

### Booking
- booking_id (auto-generated), user, room
- check_in, check_out, guests, total_price
- status (PENDING, CONFIRMED, CANCELLED, COMPLETED)
- special_requests
- Methods: get_duration_days(), calculate_total_price()

### Review
- booking (OneToOne), user, room
- rating (1-5), comment
- created_at

### ContactMessage
- name, email, subject, message, is_read

## Forms

### BookingForm
- Date pickers with validation
- Guest count with room capacity validation
- Availability checking
- Special requests textarea

### ReviewForm
- Star rating selector (1-5)
- Comment textarea

### ContactForm
- Name, email, subject, message fields

### CustomUserCreationForm
- Registration with email validation
- Password confirmation

### UserUpdateForm
- Profile editing with all CustomUser fields

## Admin Features

### Room Administration
- Image preview in list
- List filter by category, availability, floor
- Search by room number and description

### Booking Administration
- Color-coded status display
- Status change actions
- Date-based filtering
- Quick actions for bulk status updates

### Review Administration
- Star rating display
- Search by user and room

### Contact Message Administration
- Read/Unread status badges
- Quick actions for batch marking

## Customization

### Change Theme Colors
Edit `static/css/style.css`:
```css
:root {
    --primary-color: #1a2a4a;        /* Change this */
    --secondary-color: #c9a84c;      /* Change this */
}
```

### Add Room Image Upload
- Place images in `media/rooms/` directory
- Upload via admin or update room model

### Configure Email
Update `.env`:
```
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your_email@gmail.com
EMAIL_HOST_PASSWORD=your_app_password
```

### Deploy to Production
1. Set `DEBUG=False` in `.env`
2. Update `ALLOWED_HOSTS` with your domain
3. Use PostgreSQL instead of SQLite
4. Set strong `SECRET_KEY`
5. Run `python manage.py collectstatic`
6. Use Gunicorn and Nginx for serving

## API Endpoints

### GET Endpoints
- `/rooms/` - List rooms with filters
- `/rooms/<id>/` - Room details
- `/my-bookings/` - User's bookings
- `/dashboard/` - Admin statistics

### POST Endpoints
- `/accounts/register/` - New user registration
- `/accounts/login/` - User login
- `/rooms/<id>/book/` - Create booking
- `/booking/<id>/confirm/` - Confirm booking
- `/booking/<id>/review/` - Add review
- `/contact/` - Submit contact form

## Testing

### Test Booking Workflow
1. Register or login as a user
2. Browse rooms at `/rooms/`
3. Click on a room to view details
4. Click "Book Now" and fill in dates
5. Review booking and confirm
6. View booking in "My Bookings"
7. After stay, add a review

### Test Admin Features
1. Login as admin at `/accounts/login/`
2. Access dashboard at `/dashboard/`
3. Visit admin panel at `/admin/`
4. Manage rooms, bookings, and reviews

## Troubleshooting

### Migration Errors
```bash
# Clear migrations and start fresh
python manage.py migrate zero
python manage.py migrate
```

### Static Files Not Loading
```bash
python manage.py collectstatic --noinput
```

### Database Issues
```bash
# Reset database
rm db.sqlite3
python manage.py migrate
python manage.py seed_data
```

### Virtual Environment Issues
```bash
# Deactivate and reactivate
deactivate
venv\Scripts\activate  # Windows
source venv/bin/activate  # Mac/Linux
```

## Performance Tips

1. **Enable Database Query Caching**
   ```python
   CACHES = {
       'default': {
           'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
       }
   }
   ```

2. **Optimize Images**
   - Use appropriate image sizes
   - Consider using CDN in production

3. **Database Indexing**
   - Already configured on booking dates
   - Add more as needed based on queries

4. **Use PostgreSQL in Production**
   - More robust than SQLite
   - Better concurrency handling

## Security Best Practices

✅ **Implemented**
- CSRF protection on all forms
- Password hashing with Django's default
- SQL injection prevention via ORM
- Authentication required for sensitive views

⚠️ **For Production**
- Change SECRET_KEY in `.env`
- Set DEBUG=False
- Use HTTPS only
- Regular security updates
- Backup your database
- Monitor admin access logs

## File Upload Configuration

The system supports image uploads for:
- Room images (`media/rooms/`)
- User profile pictures (`media/profile_pictures/`)

Ensure `media/` directory is writable:
```bash
chmod 755 media/
```

## Database Management

### Backup
```bash
python manage.py dumpdata > backup.json
```

### Restore
```bash
python manage.py loaddata backup.json
```

### Export to CSV
```python
from django.core import management
management.call_command('dumpdata', 'core.booking', format='json')
```

## Additional Resources

- [Django Documentation](https://docs.djangoproject.com/)
- [Bootstrap Documentation](https://getbootstrap.com/docs/)
- [Python decouple Docs](https://github.com/henriquebastos/python-decouple)
- [Pillow Documentation](https://pillow.readthedocs.io/)

## License

This project is provided as-is for educational and commercial use.

## Support

For issues or questions:
1. Check the Troubleshooting section
2. Review Django error messages
3. Check browser console for JavaScript errors
4. Verify all migrations are applied

## Version Info

- **Django:** 6.0.4
- **Python:** 3.11+
- **Bootstrap:** 5.3.0
- **Last Updated:** May 2024

---

**Happy Booking! 🏨✨**
