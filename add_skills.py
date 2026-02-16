# Quick script to add common skills to your database
# Run this in Django shell: python manage.py shell

from skills.models import Skill

# List of common skills to add
common_skills = [
    ("Python Programming", "Learn to code in Python"),
    ("JavaScript", "Web development with JavaScript"),
    ("Web Development", "Build websites and web applications"),
    ("Django", "Python web framework"),
    ("React", "JavaScript library for building UIs"),
    ("Guitar", "Learn to play guitar"),
    ("Piano", "Learn to play piano"),
    ("Cooking", "Culinary skills and recipes"),
    ("Photography", "Digital photography and editing"),
    ("Graphic Design", "Design with tools like Photoshop, Illustrator"),
    ("Public Speaking", "Improve presentation and speaking skills"),
    ("English Language", "Learn or improve English"),
    ("Spanish Language", "Learn or improve Spanish"),
    ("Data Science", "Data analysis and machine learning"),
    ("Digital Marketing", "SEO, social media, and online marketing"),
]

# Create skills
created_count = 0
for name, description in common_skills:
    skill, created = Skill.objects.get_or_create(
        name=name,
        defaults={'description': description}
    )
    if created:
        created_count += 1
        print(f"✅ Created: {name}")
    else:
        print(f"⏭️  Already exists: {name}")

print(f"\n🎉 Done! Created {created_count} new skills.")
