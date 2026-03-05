"""
GainZ App — Firebase Seed Data Script
======================================
Run this ONCE to populate Firebase with realistic dummy data.
Usage: python seed_data.py
"""

import firebase_admin
from firebase_admin import credentials, firestore, auth
from datetime import datetime, timedelta
import random
import json
import os
from dotenv import load_dotenv

load_dotenv()

# =================== FIREBASE INIT ===================
cred = credentials.Certificate('firebase/serviceAccountKey.json')
firebase_admin.initialize_app(cred)
db = firestore.client()

# =================== CONFIG ===================
# Change these to match the test account you want to create
TEST_EMAIL = "aditya@gmail.com"
TEST_PASSWORD = "aditya12"
TEST_USER_NAME = "Beast"

print("🚀 Starting GainZ seed data script...")
print("=" * 50)

# =================== CREATE AUTH USER ===================
print("\n👤 Creating Firebase Auth user...")
try:
    user = auth.create_user(
        email=TEST_EMAIL,
        password=TEST_PASSWORD,
        display_name=TEST_USER_NAME
    )
    USER_ID = user.uid
    print(f"✅ Auth user created: {TEST_EMAIL}")
    print(f"   UID: {USER_ID}")
except Exception as e:
    if "EMAIL_EXISTS" in str(e) or "email-already-exists" in str(e):
        user = auth.get_user_by_email(TEST_EMAIL)
        USER_ID = user.uid
        print(f"ℹ️  User already exists, using existing UID: {USER_ID}")
    else:
        print(f"❌ Error creating user: {e}")
        raise e

# =================== DATES SETUP ===================
today = datetime.now()
start_date = today - timedelta(days=37)  # 5+ weeks ago

# =================== USER PROFILE ===================
print("\n📋 Creating user profile...")
db.collection('users').document(USER_ID).set({
    'name': TEST_USER_NAME,
    'email': TEST_EMAIL,
    'goal': 'Build Muscle',
    'joined': start_date.isoformat(),
    'createdAt': firestore.SERVER_TIMESTAMP
})

# Body stats
db.collection('users').document(USER_ID).collection('bodyStats').document('current').set({
    'weight': 78.5,
    'height': 178,
    'chest': 102,
    'waist': 81,
    'arm': 38,
    'bodyFat': 14.2,
    'hip': 97,
    'thigh': 58,
    'updatedAt': firestore.SERVER_TIMESTAMP
})
print("✅ Profile and body stats saved")

# =================== WEEKLY SPLIT ===================
print("\n📅 Creating weekly split...")
db.collection('users').document(USER_ID).collection('split').document('current').set({
    'days': ['Push Day', 'Pull Day', 'Leg Day', 'Rest', 'Push Day', 'Pull Day', 'Rest'],
    'types': ['push', 'pull', 'legs', 'rest', 'push', 'pull', 'rest'],
    'updatedAt': firestore.SERVER_TIMESTAMP
})
print("✅ Split saved")

# =================== NUTRITION ===================
print("\n🥗 Creating nutrition targets...")
db.collection('users').document(USER_ID).set({
    'nutrition': {
        'calories': 2850,
        'protein': 157,
        'carbs': 342,
        'fats': 71,
        'goal': 'bulk',
        'weight': 78.5,
        'height': 178,
        'age': 22,
        'activity': 1.725
    }
}, merge=True)
print("✅ Nutrition saved")

# =================== EXERCISE DATA ===================
PUSH_EXERCISES = [
    {'name': 'Bench Press',       'base_weight': 80,  'progression': 2.5},
    {'name': 'Overhead Press',    'base_weight': 55,  'progression': 1.25},
    {'name': 'Incline DB Press',  'base_weight': 30,  'progression': 1.0},
    {'name': 'Lateral Raises',    'base_weight': 12,  'progression': 0.5},
    {'name': 'Tricep Pushdown',   'base_weight': 40,  'progression': 1.0},
    {'name': 'Cable Chest Fly',   'base_weight': 25,  'progression': 0.5},
]

PULL_EXERCISES = [
    {'name': 'Pull-ups',          'base_weight': 10,  'progression': 1.25},
    {'name': 'Barbell Row',       'base_weight': 75,  'progression': 2.5},
    {'name': 'Cable Row',         'base_weight': 60,  'progression': 1.0},
    {'name': 'Face Pulls',        'base_weight': 30,  'progression': 0.5},
    {'name': 'Bicep Curl',        'base_weight': 16,  'progression': 0.5},
    {'name': 'Hammer Curl',       'base_weight': 14,  'progression': 0.5},
]

LEGS_EXERCISES = [
    {'name': 'Squat',             'base_weight': 100, 'progression': 2.5},
    {'name': 'Romanian Deadlift', 'base_weight': 90,  'progression': 2.5},
    {'name': 'Leg Press',         'base_weight': 140, 'progression': 5.0},
    {'name': 'Leg Curl',          'base_weight': 45,  'progression': 1.0},
    {'name': 'Calf Raises',       'base_weight': 60,  'progression': 1.0},
    {'name': 'Lunges',            'base_weight': 20,  'progression': 0.5},
]

# =================== WORKOUT SCHEDULE ===================
# Realistic schedule over 37 days — some rest days, some missed days
# 0=Mon 1=Tue 2=Wed 3=Thu 4=Fri 5=Sat 6=Sun
WORKOUT_PLAN = [
    # Week 1 (days 0-6)
    {'day_offset': 0,  'type': 'push', 'name': 'Push Day A'},
    {'day_offset': 1,  'type': 'pull', 'name': 'Pull Day A'},
    {'day_offset': 2,  'type': 'legs', 'name': 'Leg Day A'},
    {'day_offset': 4,  'type': 'push', 'name': 'Push Day B'},
    {'day_offset': 5,  'type': 'pull', 'name': 'Pull Day B'},
    # Week 2 (days 7-13)
    {'day_offset': 7,  'type': 'legs', 'name': 'Leg Day B'},
    {'day_offset': 8,  'type': 'push', 'name': 'Push Day A'},
    {'day_offset': 9,  'type': 'pull', 'name': 'Pull Day A'},
    {'day_offset': 11, 'type': 'legs', 'name': 'Leg Day A'},
    {'day_offset': 12, 'type': 'push', 'name': 'Push Day B'},
    # Week 3 (days 14-20) — slight plateau here
    {'day_offset': 14, 'type': 'pull', 'name': 'Pull Day B'},
    {'day_offset': 15, 'type': 'legs', 'name': 'Leg Day B'},
    {'day_offset': 17, 'type': 'push', 'name': 'Push Day A'},
    {'day_offset': 18, 'type': 'pull', 'name': 'Pull Day A'},
    {'day_offset': 19, 'type': 'legs', 'name': 'Leg Day A'},
    # Week 4 (days 21-27) — back on track, PRs happening
    {'day_offset': 21, 'type': 'push', 'name': 'Push Day B'},
    {'day_offset': 22, 'type': 'pull', 'name': 'Pull Day B'},
    {'day_offset': 23, 'type': 'legs', 'name': 'Leg Day B'},
    {'day_offset': 25, 'type': 'push', 'name': 'Push Day A'},
    {'day_offset': 26, 'type': 'pull', 'name': 'Pull Day A'},
    # Week 5 (days 28-37) — recent streak, strong numbers
    {'day_offset': 28, 'type': 'legs', 'name': 'Leg Day A'},
    {'day_offset': 29, 'type': 'push', 'name': 'Push Day B'},
    {'day_offset': 30, 'type': 'pull', 'name': 'Pull Day B'},
    {'day_offset': 32, 'type': 'legs', 'name': 'Leg Day B'},
    {'day_offset': 33, 'type': 'push', 'name': 'Push Day A'},
    {'day_offset': 34, 'type': 'pull', 'name': 'Pull Day A'},
    {'day_offset': 35, 'type': 'legs', 'name': 'Leg Day A'},
    {'day_offset': 36, 'type': 'push', 'name': 'Push Day B'},
]

def get_exercises_for_type(workout_type, day_offset, session_num):
    """Get exercises with progressive overload applied"""

    # Plateau effect: weeks 2-3 have minimal progression
    is_plateau = 14 <= day_offset <= 21

    if workout_type == 'push':
        exercises_template = PUSH_EXERCISES
    elif workout_type == 'pull':
        exercises_template = PULL_EXERCISES
    else:
        exercises_template = LEGS_EXERCISES

    exercises = []
    for ex in exercises_template[:5]:  # 5 exercises per workout
        # Progressive overload — add weight every ~2 sessions
        progression_multiplier = session_num // 2
        if is_plateau:
            progression_multiplier = max(0, progression_multiplier - 1)

        weight = ex['base_weight'] + (progression_multiplier * ex['progression'])
        weight = round(weight * 2) / 2  # round to nearest 0.5

        # Slight randomness to look realistic
        sets = random.choice([3, 4, 4, 4])
        reps = random.choice([8, 8, 10, 10, 12])

        exercises.append({
            'name': ex['name'],
            'sets': sets,
            'reps': reps,
            'weight': weight
        })

    return exercises

def calc_volume(exercises):
    total = 0
    for ex in exercises:
        total += ex['sets'] * ex['reps'] * ex['weight']
    return round(total)

# =================== CREATE WORKOUTS ===================
print(f"\n💪 Creating {len(WORKOUT_PLAN)} workouts...")

prs = {}  # Track PRs as we go
session_counts = {'push': 0, 'pull': 0, 'legs': 0}
batch = db.batch()
workout_count = 0

for i, workout_plan in enumerate(WORKOUT_PLAN):
    day_offset = workout_plan['day_offset']
    workout_type = workout_plan['type']
    workout_name = workout_plan['name']

    session_num = session_counts[workout_type]
    session_counts[workout_type] += 1

    # Calculate workout date
    workout_date = start_date + timedelta(days=day_offset)
    # Add some time variation (morning/evening workouts)
    hour = random.choice([7, 8, 9, 17, 18, 19, 20])
    workout_date = workout_date.replace(hour=hour, minute=random.randint(0, 59))

    exercises = get_exercises_for_type(workout_type, day_offset, session_num)
    volume = calc_volume(exercises)

    # Check for new PRs
    new_prs = []
    for ex in exercises:
        ex_name = ex['name']
        ex_weight = ex['weight']
        if ex_name not in prs or ex_weight > prs[ex_name]:
            if ex_name in prs:  # Only count as PR if we have a previous record
                new_prs.append({'name': ex_name, 'weight': ex_weight})
            prs[ex_name] = ex_weight

    # Save workout to Firestore
    workout_ref = db.collection('workouts').document()
    workout_data = {
        'userId': USER_ID,
        'name': workout_name,
        'type': workout_type,
        'date': workout_date.isoformat(),
        'exercises': exercises,
        'volume': volume,
        'newPRs': new_prs,
        'createdAt': workout_date.isoformat()
    }
    batch.set(workout_ref, workout_data)
    workout_count += 1

    # Commit every 10 to avoid batch limits
    if workout_count % 10 == 0:
        batch.commit()
        batch = db.batch()
        print(f"   Saved {workout_count} workouts...")

# Commit remaining
batch.commit()
print(f"✅ All {workout_count} workouts saved!")

# =================== SAVE PRs ===================
print("\n🏆 Saving Personal Records...")
pr_data = {}
for ex_name, weight in prs.items():
    pr_data[ex_name.replace(' ', '_').replace('-', '_')] = {
        'weight': weight,
        'exercise': ex_name,
        'date': (start_date + timedelta(days=random.randint(20, 36))).isoformat()
    }

db.collection('prs').document(USER_ID).set(pr_data)
print(f"✅ {len(pr_data)} PRs saved:")
for ex_name, data in pr_data.items():
    print(f"   {data['exercise']}: {data['weight']}kg")

# =================== SUMMARY ===================
print("\n" + "=" * 50)
print("🎉 SEED DATA COMPLETE!")
print("=" * 50)
print(f"\n📧 Login Email:    {TEST_EMAIL}")
print(f"🔑 Password:       {TEST_PASSWORD}")
print(f"👤 Name:           {TEST_USER_NAME}")
print(f"💪 Workouts:       {workout_count}")
print(f"🏆 PRs:            {len(pr_data)}")
print(f"📅 Date Range:     {start_date.strftime('%b %d')} → {today.strftime('%b %d, %Y')}")
print(f"\n✅ Open your app and login with the credentials above!")
print("=" * 50)