"""Conferir ou exigir Game Stability em main. Requer gh autenticado no GitHub."""
import argparse
import json
import subprocess
import sys

REPO = "brunotellesbt-sys/AiKalicaAiCrlBR"
CHECK = "Game Stability"
ACTIONS = 15368
RULE = {
    "name": CHECK,
    "target": "branch",
    "enforcement": "active",
    "bypass_actors": [],
    "conditions": {"ref_name": {"include": ["refs/heads/main"], "exclude": []}},
    "rules": [{
        "type": "required_status_checks",
        "parameters": {
            "strict_required_status_checks_policy": False,
            "required_status_checks": [{"context": CHECK, "integration_id": ACTIONS}],
        },
    }],
}


def api(path, body=None):
    cmd = ["gh", "api", "--hostname", "github.com", f"repos/{REPO}/{path}"]
    if body is not None:
        cmd += ["--method", "POST", "--input", "-"]
    result = subprocess.run(cmd, input=json.dumps(body) if body else None,
                            capture_output=True, text=True, check=False)
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or f"Falha do GitHub em {path}")
    return json.loads(result.stdout)


def required():
    # Esta consulta devolve apenas as regras ativas aplicáveis a main.
    for rule in api("rules/branches/main"):
        if rule["type"] == "required_status_checks":
            for item in rule["parameters"]["required_status_checks"]:
                if item["context"] == CHECK and item.get("integration_id") == ACTIONS:
                    return True
    classic = api("branches/main")["protection"].get("required_status_checks", {})
    return classic.get("enforcement_level") == "everyone" and any(
        item["context"] == CHECK and item.get("app_id") == ACTIONS
        for item in classic.get("checks", [])
    )


def ensure(apply=False):
    if required():
        return True
    if not apply:
        return False
    runs = api("commits/main/check-runs?check_name=Game%20Stability&filter=latest")
    if not any(r["name"] == CHECK and r["app"]["id"] == ACTIONS and r["conclusion"] == "success"
               for r in runs["check_runs"]):
        raise RuntimeError("Falta uma execução bem-sucedida do GitHub Actions em main")
    page = 1
    while True:
        rules = api(f"rulesets?includes_parents=true&per_page=100&page={page}")
        if any(r["name"] == CHECK for r in rules):
            raise RuntimeError("Já há uma regra com esse nome. Confira a configuração existente")
        if len(rules) < 100:
            break
        page += 1
    # Acrescentar uma regra independente. Nunca regravar a proteção existente.
    created = api("rulesets", RULE)
    if not required():
        raise RuntimeError(f"Regra {created['id']} criada. Confira novamente sem --apply")
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help=f"Adicionar a regra em {REPO}")
    try:
        if not ensure(parser.parse_args().apply):
            sys.exit("Game Stability ainda não consta como obrigatório para main")
    except (OSError, ValueError, RuntimeError) as error:
        sys.exit(str(error))
    print("Game Stability consta como obrigatório para main. Verifique o bloqueio em um PR com falha.")
