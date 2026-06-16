temp_organizers = [
    {
        "id": 1,
        "full_name": "Artem Turishchev",
        "email": "artem.organizer@example.com",
        "phone": "+79990000001",
        "role": "organizer",
    },
    {
        "id": 2,
        "full_name": "Maria Ivanova",
        "email": "maria.organizer@example.com",
        "phone": "+79990000002",
        "role": "organizer",
    },
]

temp_hackathons = [
    {
        "id": 1,
        "title": "ITMO AI Hack",
        "description": "Hackathon for AI products in education.",
        "status": "registration_open",
        "start_date": "2026-03-20",
        "end_date": "2026-03-22",
        "organizer": temp_organizers[0],
        "tasks": [
            {
                "id": 1,
                "title": "Learning assistant",
                "description": "Create a prototype that helps students plan study sessions.",
                "requirements": "FastAPI backend, documented API, public repository.",
                "evaluation_criteria": "Usefulness, technical quality, presentation.",
            },
            {
                "id": 2,
                "title": "Course analytics",
                "description": "Build a dashboard concept for course progress analytics.",
                "requirements": "Data model, API prototype, demo screenshots.",
                "evaluation_criteria": "Clarity, feasibility, value for teachers.",
            },
        ],
    },
    {
        "id": 2,
        "title": "Green City Hack",
        "description": "Competition for urban sustainability services.",
        "status": "planned",
        "start_date": "2026-04-10",
        "end_date": "2026-04-12",
        "organizer": temp_organizers[1],
        "tasks": [
            {
                "id": 3,
                "title": "Waste sorting helper",
                "description": "Design a service that explains how to sort household waste.",
                "requirements": "Prototype, API, task description.",
                "evaluation_criteria": "Social impact, UX, implementation quality.",
            }
        ],
    },
]
