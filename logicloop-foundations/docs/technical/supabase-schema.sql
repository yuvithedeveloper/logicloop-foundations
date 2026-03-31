CREATE EXTENSION IF NOT EXISTS pgcrypto;

DO $$ BEGIN
    CREATE TYPE user_role AS ENUM ('student', 'admin');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE publish_status AS ENUM ('draft', 'published', 'archived');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE experience_level AS ENUM ('beginner', 'restart');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE enrollment_status AS ENUM ('active', 'completed', 'paused');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE lesson_type AS ENUM ('concept', 'exercise_intro', 'walkthrough', 'project_prep');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE exercise_type AS ENUM ('mcq', 'logic_trace', 'code_reading', 'code_writing', 'short_answer');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE validation_type AS ENUM ('rule_based', 'test_based', 'manual', 'ai_assisted');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE project_type AS ENUM ('mini_project', 'capstone');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE project_step_type AS ENUM ('setup', 'planning', 'ui', 'api', 'database', 'integration', 'validation', 'reflection', 'deployment');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE submission_type AS ENUM ('exercise', 'quiz', 'project_step', 'project_final');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE submission_status AS ENUM ('pending', 'passed', 'failed', 'needs_review');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE progress_entity_type AS ENUM ('track', 'course', 'module', 'lesson', 'exercise', 'quiz', 'project', 'project_step');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE progress_status AS ENUM ('not_started', 'in_progress', 'completed');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE ai_session_type AS ENUM ('explain', 'hint', 'debug');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

CREATE TABLE IF NOT EXISTS users (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  email TEXT NOT NULL UNIQUE,
  full_name TEXT NOT NULL,
  supabase_user_id UUID NOT NULL UNIQUE,
  role user_role NOT NULL DEFAULT 'student',
  experience_level experience_level,
  goal_role TEXT,
  weekly_hours INTEGER CHECK (weekly_hours BETWEEN 1 AND 20),
  onboarding_completed BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS learning_paths (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  slug TEXT NOT NULL UNIQUE,
  title TEXT NOT NULL,
  description TEXT NOT NULL,
  target_persona TEXT NOT NULL,
  status publish_status NOT NULL DEFAULT 'published',
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS tracks (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  learning_path_id UUID NOT NULL REFERENCES learning_paths(id) ON DELETE CASCADE,
  slug TEXT NOT NULL UNIQUE,
  title TEXT NOT NULL,
  description TEXT NOT NULL,
  difficulty_level TEXT NOT NULL,
  estimated_hours INTEGER NOT NULL CHECK (estimated_hours > 0),
  sort_order INTEGER NOT NULL CHECK (sort_order > 0),
  status publish_status NOT NULL DEFAULT 'published',
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE (learning_path_id, sort_order)
);

CREATE TABLE IF NOT EXISTS courses (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  track_id UUID NOT NULL REFERENCES tracks(id) ON DELETE CASCADE,
  slug TEXT NOT NULL UNIQUE,
  title TEXT NOT NULL,
  description TEXT NOT NULL,
  sort_order INTEGER NOT NULL CHECK (sort_order > 0),
  estimated_hours INTEGER NOT NULL CHECK (estimated_hours > 0),
  status publish_status NOT NULL DEFAULT 'published',
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE (track_id, sort_order)
);

CREATE TABLE IF NOT EXISTS modules (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  course_id UUID NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
  slug TEXT NOT NULL UNIQUE,
  title TEXT NOT NULL,
  description TEXT NOT NULL,
  sort_order INTEGER NOT NULL CHECK (sort_order > 0),
  learning_objectives JSONB NOT NULL DEFAULT '[]'::jsonb,
  status publish_status NOT NULL DEFAULT 'published',
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE (course_id, sort_order)
);

CREATE TABLE IF NOT EXISTS lessons (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  module_id UUID NOT NULL REFERENCES modules(id) ON DELETE CASCADE,
  slug TEXT NOT NULL UNIQUE,
  title TEXT NOT NULL,
  lesson_type lesson_type NOT NULL,
  sort_order INTEGER NOT NULL CHECK (sort_order > 0),
  estimated_minutes INTEGER NOT NULL CHECK (estimated_minutes > 0),
  summary TEXT NOT NULL,
  content_body JSONB NOT NULL,
  version INTEGER NOT NULL DEFAULT 1 CHECK (version > 0),
  status publish_status NOT NULL DEFAULT 'published',
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE (module_id, sort_order)
);

CREATE TABLE IF NOT EXISTS exercises (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  lesson_id UUID NOT NULL REFERENCES lessons(id) ON DELETE CASCADE,
  module_id UUID NOT NULL REFERENCES modules(id) ON DELETE CASCADE,
  slug TEXT NOT NULL UNIQUE,
  title TEXT NOT NULL,
  exercise_type exercise_type NOT NULL,
  prompt_body JSONB NOT NULL,
  starter_code TEXT,
  solution_code TEXT,
  validation_type validation_type NOT NULL,
  validation_config JSONB NOT NULL,
  difficulty TEXT NOT NULL,
  sort_order INTEGER NOT NULL CHECK (sort_order > 0),
  status publish_status NOT NULL DEFAULT 'published',
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE (lesson_id, sort_order)
);

CREATE TABLE IF NOT EXISTS quizzes (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  module_id UUID NOT NULL UNIQUE REFERENCES modules(id) ON DELETE CASCADE,
  slug TEXT NOT NULL UNIQUE,
  title TEXT NOT NULL,
  passing_score INTEGER NOT NULL CHECK (passing_score BETWEEN 0 AND 100),
  question_set JSONB NOT NULL,
  status publish_status NOT NULL DEFAULT 'published',
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS projects (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  track_id UUID NOT NULL REFERENCES tracks(id) ON DELETE CASCADE,
  course_id UUID NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
  slug TEXT NOT NULL UNIQUE,
  title TEXT NOT NULL,
  description TEXT NOT NULL,
  goal TEXT NOT NULL,
  project_type project_type NOT NULL,
  portfolio_outcome TEXT NOT NULL,
  estimated_hours INTEGER NOT NULL CHECK (estimated_hours > 0),
  difficulty TEXT NOT NULL,
  starter_repo_url TEXT,
  template_config JSONB NOT NULL DEFAULT '{}'::jsonb,
  sort_order INTEGER NOT NULL CHECK (sort_order > 0),
  status publish_status NOT NULL DEFAULT 'published',
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE (course_id, project_type)
);

CREATE TABLE IF NOT EXISTS project_steps (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  project_id UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  slug TEXT NOT NULL UNIQUE,
  title TEXT NOT NULL,
  description TEXT NOT NULL,
  step_type project_step_type NOT NULL,
  sort_order INTEGER NOT NULL CHECK (sort_order > 0),
  instruction_body JSONB NOT NULL,
  hint_config JSONB NOT NULL DEFAULT '{}'::jsonb,
  validation_type validation_type NOT NULL,
  validation_config JSONB NOT NULL,
  required_for_completion BOOLEAN NOT NULL DEFAULT TRUE,
  unlock_after_step_id UUID REFERENCES project_steps(id) ON DELETE SET NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE (project_id, sort_order)
);

CREATE TABLE IF NOT EXISTS user_track_enrollments (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  track_id UUID NOT NULL REFERENCES tracks(id) ON DELETE CASCADE,
  enrollment_status enrollment_status NOT NULL DEFAULT 'active',
  recommended BOOLEAN NOT NULL DEFAULT TRUE,
  started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  completed_at TIMESTAMPTZ,
  UNIQUE (user_id, track_id)
);

CREATE TABLE IF NOT EXISTS submissions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  exercise_id UUID REFERENCES exercises(id) ON DELETE SET NULL,
  quiz_id UUID REFERENCES quizzes(id) ON DELETE SET NULL,
  project_step_id UUID REFERENCES project_steps(id) ON DELETE SET NULL,
  submission_type submission_type NOT NULL,
  answer_payload JSONB NOT NULL,
  result_status submission_status NOT NULL,
  score INTEGER CHECK (score IS NULL OR (score BETWEEN 0 AND 100)),
  feedback_payload JSONB NOT NULL DEFAULT '{}'::jsonb,
  submitted_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CHECK (
    ((exercise_id IS NOT NULL)::int + (quiz_id IS NOT NULL)::int + (project_step_id IS NOT NULL)::int) <= 1
  )
);

CREATE TABLE IF NOT EXISTS user_progress (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  entity_type progress_entity_type NOT NULL,
  entity_id UUID NOT NULL,
  status progress_status NOT NULL DEFAULT 'not_started',
  progress_percent NUMERIC(5,2) NOT NULL DEFAULT 0 CHECK (progress_percent >= 0 AND progress_percent <= 100),
  attempts_count INTEGER NOT NULL DEFAULT 0 CHECK (attempts_count >= 0),
  last_submission_id UUID REFERENCES submissions(id) ON DELETE SET NULL,
  started_at TIMESTAMPTZ,
  completed_at TIMESTAMPTZ,
  last_accessed_at TIMESTAMPTZ,
  UNIQUE (user_id, entity_type, entity_id)
);

CREATE TABLE IF NOT EXISTS ai_sessions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  lesson_id UUID REFERENCES lessons(id) ON DELETE SET NULL,
  exercise_id UUID REFERENCES exercises(id) ON DELETE SET NULL,
  project_id UUID REFERENCES projects(id) ON DELETE SET NULL,
  project_step_id UUID REFERENCES project_steps(id) ON DELETE SET NULL,
  session_type ai_session_type NOT NULL,
  user_message TEXT NOT NULL,
  prompt_context JSONB NOT NULL,
  response_payload JSONB NOT NULL,
  token_usage_input INTEGER NOT NULL DEFAULT 0,
  token_usage_output INTEGER NOT NULL DEFAULT 0,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS event_logs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID REFERENCES users(id) ON DELETE SET NULL,
  event_name TEXT NOT NULL,
  entity_type TEXT,
  entity_id UUID,
  metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_tracks_learning_path_sort ON tracks (learning_path_id, sort_order);
CREATE INDEX IF NOT EXISTS idx_courses_track_sort ON courses (track_id, sort_order);
CREATE INDEX IF NOT EXISTS idx_modules_course_sort ON modules (course_id, sort_order);
CREATE INDEX IF NOT EXISTS idx_lessons_module_sort ON lessons (module_id, sort_order);
CREATE INDEX IF NOT EXISTS idx_exercises_lesson_sort ON exercises (lesson_id, sort_order);
CREATE INDEX IF NOT EXISTS idx_projects_track_course ON projects (track_id, course_id);
CREATE INDEX IF NOT EXISTS idx_project_steps_project_sort ON project_steps (project_id, sort_order);
CREATE INDEX IF NOT EXISTS idx_progress_user_entity ON user_progress (user_id, entity_type, entity_id);
CREATE INDEX IF NOT EXISTS idx_progress_user_status ON user_progress (user_id, status);
CREATE INDEX IF NOT EXISTS idx_submissions_user_submitted ON submissions (user_id, submitted_at DESC);
CREATE INDEX IF NOT EXISTS idx_submissions_exercise ON submissions (exercise_id) WHERE exercise_id IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_submissions_quiz ON submissions (quiz_id) WHERE quiz_id IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_submissions_project_step ON submissions (project_step_id) WHERE project_step_id IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_ai_sessions_user_created ON ai_sessions (user_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_event_logs_name_created ON event_logs (event_name, created_at DESC);
