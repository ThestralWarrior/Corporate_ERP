from services.faculty_service import get_all_faculty

faculty = get_all_faculty()

for member in faculty:
    print(member)
