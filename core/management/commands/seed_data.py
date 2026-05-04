from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from core.models import RoomCategory, Room, Booking, Review
from datetime import datetime, timedelta
from decimal import Decimal
import random

User = get_user_model()


class Command(BaseCommand):
    help = 'Populate database with sample data for testing'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting data seeding...'))

        # Clear existing data (optional)
        # RoomCategory.objects.all().delete()
        # Room.objects.all().delete()

        try:
            # Create Room Categories
            self.stdout.write('Creating room categories...')
            categories = [
                {
                    'name': 'Standard',
                    'description': 'Comfortable room with essential amenities for a pleasant stay'
                },
                {
                    'name': 'Deluxe',
                    'description': 'Spacious room with premium furnishings and modern conveniences'
                },
                {
                    'name': 'Suite',
                    'description': 'Luxurious suite with separate living area and bedroom'
                },
                {
                    'name': 'Presidential',
                    'description': 'Ultimate luxury with premium amenities and exclusive services'
                },
            ]

            category_objects = []
            for cat_data in categories:
                cat, created = RoomCategory.objects.get_or_create(
                    name=cat_data['name'],
                    defaults={'description': cat_data['description']}
                )
                category_objects.append(cat)
                status = 'Created' if created else 'Already exists'
                self.stdout.write(f'  - {cat.name}: {status}')

            # Create Rooms
            self.stdout.write('Creating rooms...')
            amenities_list = [
                'WiFi,Air Conditioning,Flat Screen TV,Mini Bar,Work Desk',
                'WiFi,Air Conditioning,Flat Screen TV,Jacuzzi,Mini Bar,City View',
                'WiFi,Air Conditioning,Smart TV,Work Area,Coffee Maker,Bathrobe',
                'WiFi,Air Conditioning,Premium Bedding,Mini Bar,Separate Living Area,City View',
            ]

            room_numbers = [
                '101', '102', '103', '104',  # Floor 1
                '201', '202', '203', '204',  # Floor 2
                '301', '302', '303', '304',  # Floor 3
            ]

            prices = [Decimal('99.99'), Decimal('149.99'), Decimal('249.99'), Decimal('499.99')]
            capacities = [2, 3, 3, 4]

            rooms_created = 0
            for idx, room_number in enumerate(room_numbers):
                category = category_objects[idx % len(category_objects)]
                floor = int(room_number[0])
                price = prices[idx % len(prices)]
                capacity = capacities[idx % len(capacities)]
                amenities = amenities_list[idx % len(amenities_list)]

                room, created = Room.objects.get_or_create(
                    room_number=room_number,
                    defaults={
                        'category': category,
                        'floor': floor,
                        'price_per_night': price,
                        'capacity': capacity,
                        'description': f'{category.name} Room {room_number} with premium amenities and comfortable bedding.',
                        'amenities': amenities,
                        'is_available': True,
                        'is_active': True,
                    }
                )
                if created:
                    rooms_created += 1
                    self.stdout.write(f'  - Room {room_number}: Created')
                else:
                    self.stdout.write(f'  - Room {room_number}: Already exists')

            # Create Users
            self.stdout.write('Creating users...')

            # Admin user
            admin_user, created = User.objects.get_or_create(
                username='admin',
                defaults={
                    'email': 'admin@hotelbooking.com',
                    'first_name': 'Admin',
                    'last_name': 'User',
                    'is_staff': True,
                    'is_superuser': True,
                }
            )
            if created:
                admin_user.set_password('admin123')
                admin_user.save()
                self.stdout.write('  - Admin user: Created')
            else:
                self.stdout.write('  - Admin user: Already exists')

            # Test users
            test_users = [
                {
                    'username': 'john',
                    'email': 'john@example.com',
                    'first_name': 'John',
                    'last_name': 'Doe',
                    'password': 'john123'
                },
                {
                    'username': 'sarah',
                    'email': 'sarah@example.com',
                    'first_name': 'Sarah',
                    'last_name': 'Smith',
                    'password': 'sarah123'
                },
            ]

            test_user_objects = []
            for user_data in test_users:
                user, created = User.objects.get_or_create(
                    username=user_data['username'],
                    defaults={
                        'email': user_data['email'],
                        'first_name': user_data['first_name'],
                        'last_name': user_data['last_name'],
                    }
                )
                if created:
                    user.set_password(user_data['password'])
                    user.save()
                    self.stdout.write(f'  - {user.username}: Created')
                else:
                    self.stdout.write(f'  - {user.username}: Already exists')
                test_user_objects.append(user)

            # Create Sample Bookings
            self.stdout.write('Creating sample bookings...')
            rooms = Room.objects.all()[:3]
            statuses = ['PENDING', 'CONFIRMED', 'COMPLETED']
            
            bookings_created = 0
            for idx, user in enumerate(test_user_objects):
                room = rooms[idx % len(rooms)]
                check_in = datetime.now().date() + timedelta(days=random.randint(1, 10))
                check_out = check_in + timedelta(days=random.randint(2, 5))
                status = statuses[idx % len(statuses)]

                # Check if booking already exists
                existing = Booking.objects.filter(
                    user=user,
                    room=room,
                    check_in=check_in,
                    check_out=check_out
                ).exists()

                if not existing:
                    booking = Booking.objects.create(
                        user=user,
                        room=room,
                        check_in=check_in,
                        check_out=check_out,
                        guests=random.randint(1, room.capacity),
                        status=status,
                        special_requests='Extra pillows please' if random.random() > 0.5 else ''
                    )
                    bookings_created += 1
                    self.stdout.write(f'  - Booking {booking.booking_id}: Created')

            # Create Sample Reviews
            self.stdout.write('Creating sample reviews...')
            completed_bookings = Booking.objects.filter(status='COMPLETED')[:2]
            
            for booking in completed_bookings:
                if not Review.objects.filter(booking=booking).exists():
                    review = Review.objects.create(
                        booking=booking,
                        user=booking.user,
                        room=booking.room,
                        rating=random.randint(4, 5),
                        comment='Great room and excellent service. Will definitely come back!'
                    )
                    self.stdout.write(f'  - Review by {review.user.username}: Created')

            self.stdout.write(self.style.SUCCESS('✓ Data seeding completed successfully!'))
            self.stdout.write(self.style.SUCCESS(f'✓ {rooms_created} rooms created'))
            self.stdout.write(self.style.SUCCESS(f'✓ {bookings_created} bookings created'))

        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'✗ Error seeding data: {str(e)}')
            )
