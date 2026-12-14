import os, pathlib, subprocess, sys
def fresh():
    if os.environ.get("VISIOFIRM_DATABASE_URL"):
        subprocess.run(["psql", "-q", "-h", "127.0.0.1", "-U", "visiofirm", "-d", "visiofirm", "-c", "DROP SCHEMA public CASCADE; CREATE SCHEMA public;"], check=True, capture_output=True)
C = "visiofirm/agent/chat.py"; A = "visiofirm/services/annotating.py"
LOCK = "        conn.execute(update(agent_session).where(agent_session.c.id == session_id).values(updated_at=_now()))\n"
B = [
    ("chat rows not locked", C, LOCK, ""),
    ("journal rows not locked", A, "        conn.execute(update(agent_session).where(agent_session.c.id == session_id).values(updated_at=_now()))\n", ""),
    ("status left as it was", C, 'model=provider.model, status="running")', "model=provider.model)"),
    ("message stored before the check", C, '''    with _lock:
        if session_id in _running:
            raise Conflict("This session is already running")
''', '''    seq = append(session_id, role, content)
    with _lock:
        if session_id in _running:
            raise Conflict("This session is already running")
'''),
    ("message stored twice", C, "        seq = append(session_id, role, content)\n", "        seq = append(session_id, role, content)\n        append(session_id, role, content)\n"),
]
missed = 0
B.insert(0, ("nothing changed", C, "MAX_STEPS = 30", "MAX_STEPS = 30"))
for name, path, old, new in B:
    p = pathlib.Path(path); s = p.read_text(encoding="utf-8")
    assert s.count(old) == 1, (name, s.count(old))
    p.write_text(s.replace(old, new), encoding="utf-8")
    fresh()
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "--no-header", "--tb=no", "tests/test_agent_chat.py"], capture_output=True, text=True)
    p.write_text(s, encoding="utf-8")
    found = (r.returncode == 1 and "error" not in r.stdout.splitlines()[-1]) if name != "nothing changed" else r.returncode != 0
    if name == "nothing changed":
        assert not found, r.stdout[-2000:]
        print("clean  nothing changed |", r.stdout.strip().splitlines()[-1]); continue
    missed += not found
    print("found " if found else "MISSED", name, "|", r.stdout.strip().splitlines()[-1], flush=True)
sys.exit(missed)
