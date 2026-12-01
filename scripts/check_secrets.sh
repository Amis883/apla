#!/bin/sh
# Run before every push:  sh scripts/check_secrets.sh
# Looks for API keys, tokens, IBANs and .env files in tracked files AND the whole git history.
PATTERN='sk-ant-|sk_(live|test)_[A-Za-z0-9]{8,}|rk_live_|whsec_[A-Za-z0-9]{8,}|ghp_[A-Za-z0-9]{20,}|github_pat_|AKIA[0-9A-Z]{16}|BEGIN (RSA |OPENSSH |EC )?PRIVATE KEY|DE[0-9]{2} ?[0-9]{4} ?[0-9]{4} ?[0-9]{4} ?[0-9]{4}'
found=0
echo "1) Files that git would upload:"
if git ls-files | grep -E '(^|/)\.env($|\.)' | grep -v '\.env\.example$'; then echo "   !! .env file is tracked"; found=1; else echo "   ok, no .env tracked"; fi
echo "2) Current files:"
if git grep -nIE "$PATTERN" -- . ':!scripts/check_secrets.sh'; then found=1; else echo "   ok"; fi
echo "3) Whole history:"
if git rev-list --all | xargs -I{} git grep -lIE "$PATTERN" {} -- . ':!scripts/check_secrets.sh' 2>/dev/null | sort -u | grep .; then found=1; else echo "   ok"; fi
[ $found = 0 ] && echo "RESULT: no secrets found" || echo "RESULT: POSSIBLE SECRET FOUND - do not push, ask for help"
exit $found
