BEGIN;

INSERT INTO "user" (id, full_name, email, phone, role, password_hash, is_active, created_at) VALUES
(1, 'Artem Turishchev', 'artem.organizer@example.com', '+79990000001', 'organizer', 'pbkdf2_sha256$zJ6vUlYwXUMTVNJdINH3QA==$OuectzTBUsUEJ3il9lVaDxJoR8wdLYZ7-unrZuamR4w=', true, NOW()),
(2, 'Maria Ivanova', 'maria.organizer@example.com', '+79990000002', 'organizer', 'pbkdf2_sha256$zJ6vUlYwXUMTVNJdINH3QA==$OuectzTBUsUEJ3il9lVaDxJoR8wdLYZ7-unrZuamR4w=', true, NOW()),
(3, 'Ivan Petrov', 'ivan.participant@example.com', '+79990000003', 'participant', 'pbkdf2_sha256$zJ6vUlYwXUMTVNJdINH3QA==$OuectzTBUsUEJ3il9lVaDxJoR8wdLYZ7-unrZuamR4w=', true, NOW()),
(4, 'Anna Smirnova', 'anna.participant@example.com', '+79990000004', 'participant', 'pbkdf2_sha256$zJ6vUlYwXUMTVNJdINH3QA==$OuectzTBUsUEJ3il9lVaDxJoR8wdLYZ7-unrZuamR4w=', true, NOW()),
(5, 'Pavel Sokolov', 'pavel.participant@example.com', '+79990000005', 'participant', 'pbkdf2_sha256$zJ6vUlYwXUMTVNJdINH3QA==$OuectzTBUsUEJ3il9lVaDxJoR8wdLYZ7-unrZuamR4w=', true, NOW()),
(6, 'Elena Morozova', 'elena.participant@example.com', '+79990000006', 'participant', 'pbkdf2_sha256$zJ6vUlYwXUMTVNJdINH3QA==$OuectzTBUsUEJ3il9lVaDxJoR8wdLYZ7-unrZuamR4w=', true, NOW());

INSERT INTO hackathon (id, title, description, status, start_date, end_date, organizer_id, created_at) VALUES
(1, 'ITMO AI Hack', 'Hackathon for AI products in education.', 'registration_open', '2026-03-20', '2026-03-22', 1, NOW()),
(2, 'Green City Hack', 'Competition for urban sustainability services.', 'planned', '2026-04-10', '2026-04-12', 2, NOW());

INSERT INTO participantregistration (id, user_id, hackathon_id, status, skills, about, registered_at, confirmed_at) VALUES
(1, 3, 1, 'approved', 'backend, python, fastapi', 'Backend developer.', NOW(), NOW()),
(2, 4, 1, 'approved', 'design, ux, presentations', 'Product designer.', NOW(), NOW()),
(3, 5, 1, 'approved', 'analytics, sql, dashboards', 'Data analyst.', NOW(), NOW()),
(4, 6, 1, 'approved', 'frontend, react, ui', 'Frontend developer.', NOW(), NOW()),
(5, 3, 2, 'approved', 'backend, product', 'Wants to build green city services.', NOW(), NOW()),
(6, 6, 2, 'pending', 'frontend, product', 'Waiting for organizer confirmation.', NOW(), NULL);

INSERT INTO task (id, title, description, requirements, evaluation_criteria, hackathon_id, created_at) VALUES
(1, 'Learning assistant', 'Create a prototype that helps students plan study sessions.', 'FastAPI backend, documented API, public repository.', 'Usefulness, technical quality, presentation.', 1, NOW()),
(2, 'Course analytics', 'Build a dashboard concept for course progress analytics.', 'Data model, API prototype, demo screenshots.', 'Clarity, feasibility, value for teachers.', 1, NOW()),
(3, 'Waste sorting helper', 'Design a service that explains how to sort household waste.', 'Prototype, API, task description.', 'Social impact, UX, implementation quality.', 2, NOW());

INSERT INTO team (id, name, description, hackathon_id, created_at) VALUES
(1, 'Neural Ninjas', 'Team focused on AI education tools.', 1, NOW()),
(2, 'Data Wizards', 'Team focused on analytics and dashboards.', 1, NOW()),
(3, 'Eco Stack', 'Team building green city services.', 2, NOW());

INSERT INTO teammember (user_id, team_id, member_role, joined_at) VALUES
(3, 1, 'captain', NOW()),
(4, 1, 'designer', NOW()),
(5, 2, 'data analyst', NOW()),
(6, 2, 'frontend developer', NOW()),
(3, 3, 'captain', NOW());

INSERT INTO submission (id, team_id, task_id, uploaded_by_id, title, description, repository_url, demo_url, created_at) VALUES
(1, 1, 1, 3, 'StudyFlow AI', 'Assistant for study planning.', 'https://github.com/example/studyflow-ai', 'https://demo.example.com/studyflow', NOW()),
(2, 2, 2, 5, 'CoursePulse', 'Course analytics dashboard prototype.', 'https://github.com/example/coursepulse', NULL, NOW());

INSERT INTO evaluation (id, submission_id, judge_id, score, comment, created_at) VALUES
(1, 1, 1, 92, 'Strong technical prototype and clear value.', NOW()),
(2, 2, 1, 85, 'Good analytics idea, needs more polish.', NOW());

SELECT setval(pg_get_serial_sequence('"user"', 'id'), 6, true);
SELECT setval(pg_get_serial_sequence('hackathon', 'id'), 2, true);
SELECT setval(pg_get_serial_sequence('participantregistration', 'id'), 6, true);
SELECT setval(pg_get_serial_sequence('task', 'id'), 3, true);
SELECT setval(pg_get_serial_sequence('team', 'id'), 3, true);
SELECT setval(pg_get_serial_sequence('submission', 'id'), 2, true);
SELECT setval(pg_get_serial_sequence('evaluation', 'id'), 2, true);

COMMIT;
