/**
 * O esquema local espelha `packages/db/src/schema/bora-treinar.ts`, com os mesmos nomes de tabela
 * e de coluna, sem a família da central nem as contas: um aparelho é uma família. Datas são
 * milissegundos (INTEGER); `week_start` continua AAAA-MM-DD; JSON vai em TEXT; booleanos em 0/1.
 *
 * Cada item de MIGRACOES roda uma vez, na ordem, anotado na tabela `_migracoes`.
 */
export const MIGRACOES: string[] = [
  `
  CREATE TABLE families (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    reminder_days INTEGER NOT NULL DEFAULT 0 CHECK (reminder_days BETWEEN 0 AND 127),
    reminder_hour INTEGER NOT NULL DEFAULT 18 CHECK (reminder_hour BETWEEN 0 AND 23),
    timezone TEXT NOT NULL DEFAULT 'America/Sao_Paulo',
    created_at INTEGER NOT NULL
  );

  CREATE TABLE profiles (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL CHECK (length(name) BETWEEN 1 AND 30),
    color TEXT NOT NULL,
    intensity TEXT NOT NULL DEFAULT 'normal' CHECK (intensity IN ('leve', 'normal', 'forte')),
    weekly_goal INTEGER NOT NULL DEFAULT 3 CHECK (weekly_goal BETWEEN 1 AND 7),
    minutes_pref INTEGER CHECK (minutes_pref IS NULL OR minutes_pref IN (10, 20, 30)),
    onboarded_at INTEGER,
    created_at INTEGER NOT NULL
  );

  CREATE TABLE chain_progress (
    profile_id TEXT NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    chain_id TEXT NOT NULL,
    level INTEGER NOT NULL DEFAULT 0 CHECK (level >= 0),
    bonus INTEGER NOT NULL DEFAULT 0 CHECK (bonus >= 0),
    streak INTEGER NOT NULL DEFAULT 0 CHECK (streak >= 0),
    struggle INTEGER NOT NULL DEFAULT 0,
    updated_at INTEGER NOT NULL,
    PRIMARY KEY (profile_id, chain_id)
  );

  CREATE TABLE sessions (
    id TEXT PRIMARY KEY,
    profile_id TEXT NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    workout_ref TEXT NOT NULL,
    workout_name TEXT NOT NULL,
    started_at INTEGER NOT NULL,
    duration_seconds INTEGER NOT NULL CHECK (duration_seconds BETWEEN 0 AND 14400),
    mode TEXT NOT NULL CHECK (mode IN ('camera', 'manual', 'pareado')),
    feeling TEXT CHECK (feeling IS NULL OR feeling IN ('facil', 'na_medida', 'dificil')),
    ended_early INTEGER NOT NULL DEFAULT 0,
    group_id TEXT,
    created_at INTEGER NOT NULL
  );
  CREATE INDEX sessions_profile_started ON sessions (profile_id, started_at);
  CREATE INDEX sessions_group ON sessions (group_id) WHERE group_id IS NOT NULL;

  CREATE TABLE set_logs (
    session_id TEXT NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    position INTEGER NOT NULL,
    exercise_id TEXT NOT NULL,
    kind TEXT NOT NULL CHECK (kind IN ('reps', 'hold')),
    target INTEGER,
    reps INTEGER NOT NULL DEFAULT 0 CHECK (reps >= 0),
    partials INTEGER NOT NULL DEFAULT 0 CHECK (partials >= 0),
    hold_seconds INTEGER NOT NULL DEFAULT 0 CHECK (hold_seconds >= 0),
    seconds INTEGER NOT NULL DEFAULT 0 CHECK (seconds >= 0),
    issues TEXT NOT NULL DEFAULT '{}',
    PRIMARY KEY (session_id, position)
  );

  CREATE TABLE custom_workouts (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL CHECK (length(name) BETWEEN 1 AND 40),
    subtitle TEXT NOT NULL DEFAULT '',
    level TEXT NOT NULL,
    focus TEXT NOT NULL,
    blocks TEXT NOT NULL,
    created_at INTEGER NOT NULL,
    updated_at INTEGER NOT NULL
  );

  CREATE TABLE challenges (
    id TEXT PRIMARY KEY,
    profile_id TEXT REFERENCES profiles(id) ON DELETE CASCADE,
    week_start TEXT NOT NULL,
    metric TEXT NOT NULL CHECK (metric IN ('repeticoes', 'minutos', 'treinos', 'exercicio')),
    exercise_id TEXT,
    target INTEGER NOT NULL CHECK (target BETWEEN 1 AND 100000),
    created_at INTEGER NOT NULL
  );
  CREATE UNIQUE INDEX challenges_family_week ON challenges (week_start) WHERE profile_id IS NULL;
  CREATE UNIQUE INDEX challenges_profile_week ON challenges (profile_id, week_start)
    WHERE profile_id IS NOT NULL;

  CREATE TABLE achievements (
    profile_id TEXT NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    achievement_id TEXT NOT NULL,
    session_id TEXT REFERENCES sessions(id) ON DELETE SET NULL,
    earned_at INTEGER NOT NULL,
    PRIMARY KEY (profile_id, achievement_id)
  );
  `,
];
