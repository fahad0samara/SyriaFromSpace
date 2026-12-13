#!/usr/bin/env python3
"""Register and execute a reproducible local processing run.

Input spec is JSON. Uses the local psql client and never stores credentials.
Only use against the loopback development database.
"""
from __future__ import annotations
import argparse, hashlib, json, os, platform, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

DB = {"host": "127.0.0.1", "port": "55440", "user": "postgres", "dbname": "syria_national_dev"}

def sqlq(value):
    return "'" + str(value).replace("'", "''") + "'"

def jsonq(value):
    return sqlq(json.dumps(value, ensure_ascii=False, separators=(",", ":"))) + "::jsonb"

def psql(sql, tuples=False):
    cmd = ["psql", "-X", "-v", "ON_ERROR_STOP=1", "-h", DB["host"], "-p", DB["port"],
           "-U", DB["user"], "-d", DB["dbname"]]
    if tuples:
        cmd += ["-At"]
    cmd += ["-c", sql]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        raise RuntimeError(r.stderr.strip() or r.stdout.strip() or "psql failed")
    return r.stdout.strip()

def file_info(raw):
    p = Path(raw).expanduser().resolve()
    if not p.is_file():
        raise FileNotFoundError(f"Expected file does not exist: {p}")
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return p, h.hexdigest(), p.stat().st_size

def add_io(run_id, role, uri, kind, digest, size, count, desc, metadata=None):
    sql = ("INSERT INTO platform.processing_run_io "
           "(run_id,io_role,resource_uri,resource_type,sha256,size_bytes,record_count,description,metadata) VALUES ("
           f"{int(run_id)},{sqlq(role)},{sqlq(uri)},{sqlq(kind)},"
           f"{sqlq(digest) if digest else 'NULL'},{int(size) if size is not None else 'NULL'},"
           f"{int(count) if count is not None else 'NULL'},{sqlq(desc)},{jsonq(metadata or {})}) "
           "ON CONFLICT (run_id,io_role,resource_uri) DO NOTHING;")
    psql(sql)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--spec", required=True, help="Path to JSON run specification")
    args = ap.parse_args()
    spec_path = Path(args.spec).expanduser().resolve()
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    required = ("run_code", "pipeline_name", "command")
    missing = [k for k in required if not spec.get(k)]
    if missing:
        raise ValueError("Missing required spec keys: " + ", ".join(missing))
    if not isinstance(spec["command"], list) or not all(isinstance(x, str) for x in spec["command"]):
        raise ValueError("'command' must be an argument array, not a shell string")
    workdir = Path(spec.get("working_directory") or os.getcwd()).resolve()
    if not workdir.is_dir():
        raise NotADirectoryError(workdir)
    log_dir = Path(spec.get("log_directory") or (spec_path.parent / "run_logs")).resolve()
    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / (spec["run_code"].replace("/", "_").replace("\\", "_") + ".log")
    env_meta = {"python": sys.version.split()[0], "platform": platform.platform(),
                "working_directory": str(workdir), "runner": "register_processing_run.py"}
    run_sql = ("INSERT INTO platform.processing_run "
        "(run_code,pipeline_name,pipeline_version,code_repository,code_commit,parameters,environment_json,"
        "started_at,status,operator_label,log_uri) VALUES ("
        f"{sqlq(spec['run_code'])},{sqlq(spec['pipeline_name'])},"
        f"{sqlq(spec['pipeline_version']) if spec.get('pipeline_version') else 'NULL'},"
        f"{sqlq(spec['code_repository']) if spec.get('code_repository') else 'NULL'},"
        f"{sqlq(spec['code_commit']) if spec.get('code_commit') else 'NULL'},"
        f"{jsonq(spec.get('parameters', {}))},{jsonq(env_meta)},now(),'running',"
        f"{sqlq(spec['operator_label']) if spec.get('operator_label') else 'NULL'},{sqlq(log_path.as_uri())}) RETURNING run_id;")
    run_id = int(psql(run_sql, tuples=True).splitlines()[-1])
    try:
        for item in spec.get("inputs", []):
            p, digest, size = file_info(item["path"])
            add_io(run_id, "input", p.as_uri(), item.get("resource_type", "file"),
                   digest, size, item.get("record_count"), item.get("description", p.name),
                   item.get("metadata", {}))
        started = datetime.now(timezone.utc).isoformat()
        result = subprocess.run(spec["command"], cwd=str(workdir), capture_output=True,
                                text=True, encoding="utf-8", errors="replace")
        with log_path.open("w", encoding="utf-8") as log:
            log.write("COMMAND: " + json.dumps(spec["command"], ensure_ascii=False) + "\n")
            log.write("STARTED_UTC: " + started + "\n")
            log.write("EXIT_CODE: " + str(result.returncode) + "\n\nSTDOUT\n")
            log.write(result.stdout + "\n\nSTDERR\n" + result.stderr)
        for item in spec.get("outputs", []):
            p, digest, size = file_info(item["path"])
            add_io(run_id, "output", p.as_uri(), item.get("resource_type", "file"),
                   digest, size, item.get("record_count"), item.get("description", p.name),
                   item.get("metadata", {}))
        status = "succeeded" if result.returncode == 0 else "failed"
        psql(f"UPDATE platform.processing_run SET status={sqlq(status)},completed_at=now() WHERE run_id={run_id};")
        print(json.dumps({"run_id": run_id, "run_code": spec["run_code"], "status": status,
                          "exit_code": result.returncode, "log": str(log_path)}, ensure_ascii=False))
        return result.returncode
    except Exception as exc:
        psql(f"UPDATE platform.processing_run SET status='failed',completed_at=now() WHERE run_id={run_id};")
        print(json.dumps({"run_id": run_id, "run_code": spec["run_code"], "status": "failed",
                          "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        raise

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print("RUNNER_ERROR:", str(exc), file=sys.stderr)
        raise SystemExit(2)
