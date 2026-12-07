#!/usr/bin/env bash
set -euo pipefail

report=${1:-reports/static-analysis.md}
mkdir -p "$(dirname "$report")"
log_file=$(mktemp)
trap 'rm -f "$log_file"' EXIT

export NO_COLOR=1
export PYTHONDONTWRITEBYTECODE=1

printf '# Результаты статического анализа и тестов\n\n' > "$report"
printf '%s\n\n' 'Проверки приведены в порядке выполнения.' >> "$report"

overall_status=0
run_check() {
    local title=$1
    shift
    local status=0

    if "$@" > "$log_file" 2>&1; then
        printf '%s: OK\n' "$title"
    else
        status=$?
        if (( overall_status == 0 )); then
            overall_status=$status
        fi
        printf '%s: код %d\n' "$title" "$status"
    fi

    {
        printf '## %s\n\n' "$title"
        printf 'Код возврата — **%d**.\n\n' "$status"
        printf '~~~~bash\n'
        printf '%q ' "$@"
        printf '\n~~~~\n\n'
        printf '~~~~text\n'
        cat "$log_file"
        printf '\n~~~~\n\n'
    } >> "$report"
}

run_check Black black --check --diff src tests
run_check Flake8 flake8 src --extend-ignore=CCR001
run_check 'Когнитивная сложность' flake8 src --select=CCR001 --max-cognitive-complexity=7
run_check Pyrefly pyrefly check --config pyrefly.toml --python-interpreter-path "$(command -v python)"
run_check Vulture vulture src vulture_whitelist.py
run_check Bandit bandit -r src
run_check pytest python -m pytest -q

exit "$overall_status"
