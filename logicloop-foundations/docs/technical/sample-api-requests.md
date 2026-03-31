# Sample API Requests

Set a bearer token after signing in with Supabase:

```bash
export TOKEN="<supabase_access_token>"
```

## Public

```bash
curl http://localhost:8000/api/v1/health
curl http://localhost:8000/api/v1/public/track-preview
```

## Auth

```bash
curl -X POST http://localhost:8000/api/v1/auth/sync \
  -H "Content-Type: application/json" \
  -d '{
    "supabase_user_id": "11d1c2c4-8ab0-4b2d-97d3-129bb8f82d2d",
    "email": "user@example.com",
    "full_name": "Jane Doe"
  }'

curl http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer '"$TOKEN"'"
```

## Onboarding

```bash
curl -X POST http://localhost:8000/api/v1/onboarding \
  -H "Authorization: Bearer '"$TOKEN"'" \
  -H "Content-Type: application/json" \
  -d '{
    "experience_level": "beginner",
    "goal_role": "full stack developer",
    "weekly_hours": 6
  }'
```

## Curriculum

```bash
curl http://localhost:8000/api/v1/tracks \
  -H "Authorization: Bearer '"$TOKEN"'"

curl http://localhost:8000/api/v1/tracks/full-stack-foundations \
  -H "Authorization: Bearer '"$TOKEN"'"

curl http://localhost:8000/api/v1/courses/programming-logic-foundations \
  -H "Authorization: Bearer '"$TOKEN"'"

curl http://localhost:8000/api/v1/modules/how-computers-follow-instructions \
  -H "Authorization: Bearer '"$TOKEN"'"
```

## Lessons

```bash
curl http://localhost:8000/api/v1/lessons/what-programming-actually-is \
  -H "Authorization: Bearer '"$TOKEN"'"

curl -X POST http://localhost:8000/api/v1/lessons/what-programming-actually-is/start \
  -H "Authorization: Bearer '"$TOKEN"'" \
  -H "Content-Type: application/json" \
  -d '{}'

curl -X POST http://localhost:8000/api/v1/lessons/what-programming-actually-is/complete \
  -H "Authorization: Bearer '"$TOKEN"'" \
  -H "Content-Type: application/json" \
  -d '{"time_spent_seconds": 420}'
```

## Exercises

```bash
curl http://localhost:8000/api/v1/exercises/<exercise_uuid> \
  -H "Authorization: Bearer '"$TOKEN"'"

curl -X POST http://localhost:8000/api/v1/exercises/<exercise_uuid>/submit \
  -H "Authorization: Bearer '"$TOKEN"'" \
  -H "Content-Type: application/json" \
  -d '{"answer_payload":{"selected_option":"A"}}'
```

## Quizzes

```bash
curl http://localhost:8000/api/v1/quizzes/<quiz_uuid> \
  -H "Authorization: Bearer '"$TOKEN"'"

curl -X POST http://localhost:8000/api/v1/quizzes/<quiz_uuid>/submit \
  -H "Authorization: Bearer '"$TOKEN"'" \
  -H "Content-Type: application/json" \
  -d '{"answers":[{"question_id":"q1","selected_option":"B"},{"question_id":"q2","selected_option":"A"}]}'
```

## Projects

```bash
curl http://localhost:8000/api/v1/projects/daily-routine-decision-helper \
  -H "Authorization: Bearer '"$TOKEN"'"

curl http://localhost:8000/api/v1/projects/daily-routine-decision-helper/steps/define-inputs-and-outputs \
  -H "Authorization: Bearer '"$TOKEN"'"

curl -X POST http://localhost:8000/api/v1/projects/daily-routine-decision-helper/steps/define-inputs-and-outputs/submit \
  -H "Authorization: Bearer '"$TOKEN"'" \
  -H "Content-Type: application/json" \
  -d '{"answer_payload":{"checklist":{"defined_inputs":true,"defined_outputs":true},"short_answer":"The app asks how much time the user has and whether they feel tired."}}'
```

## Progress

```bash
curl http://localhost:8000/api/v1/progress/overview \
  -H "Authorization: Bearer '"$TOKEN"'"

curl http://localhost:8000/api/v1/progress/resume \
  -H "Authorization: Bearer '"$TOKEN"'"
```

## AI

```bash
curl -X POST http://localhost:8000/api/v1/ai/explain \
  -H "Authorization: Bearer '"$TOKEN"'" \
  -H "Content-Type: application/json" \
  -d '{"lesson_slug":"what-programming-actually-is","question":"Explain programming simply."}'

curl -X POST http://localhost:8000/api/v1/ai/hint \
  -H "Authorization: Bearer '"$TOKEN"'" \
  -H "Content-Type: application/json" \
  -d '{"exercise_id":"<exercise_uuid>","hint_level":1,"question":"I am stuck."}'

curl -X POST http://localhost:8000/api/v1/ai/debug \
  -H "Authorization: Bearer '"$TOKEN"'" \
  -H "Content-Type: application/json" \
  -d '{"project_step_id":"<step_uuid>","question":"Why does this fail?","error_context":{"message":"missing field"}}'
```
