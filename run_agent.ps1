# Zettelkasten Inspiration Agent — scheduled entry point.
# Invoked by Windows Task Scheduler (Thu/Sun 9am) or manually:
#   pwsh -File run_agent.ps1              full run (agent + email)
#   pwsh -File run_agent.ps1 -NoEmail     agent only
#   pwsh -File run_agent.ps1 -NoAgent     email/delivery test using today's existing output
#
# Design: claude runs headless and writes the local archive (its only side effect,
# enforced by .claude\settings.json allowlist). This wrapper — not the agent —
# handles delivery, so email works deterministically and needs no LLM permissions.

param(
    [switch]$NoEmail,
    [switch]$NoAgent
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
New-Item -ItemType Directory -Force (Join-Path $PSScriptRoot "logs") | Out-Null
$stamp = Get-Date -Format "yyyy-MM-dd-HHmm"
$log = Join-Path $PSScriptRoot "logs\run-$stamp.log"
$today = Get-Date -Format "yyyy-MM-dd"
$outFile = Join-Path $PSScriptRoot "output\$today-suggestions.md"

"[$(Get-Date -Format o)] run starting (NoEmail=$NoEmail NoAgent=$NoAgent)" | Tee-Object $log -Append

if (-not $NoAgent) {
    # Headless agent run. Model comes from the user's default; add e.g.
    # --model claude-sonnet-5 here to pin a cheaper model for scheduled runs.
    $prompt = "Invoke the zettelkasten-run skill and execute its workflow, steps 1 through 6. " +
              "This is an automated scheduled run on $today. " +
              "Write the suggestions to output/$today-suggestions.md. " +
              "Do not attempt to send email; delivery is handled outside this session."
    & claude -p $prompt 2>&1 | Tee-Object $log -Append
    if ($LASTEXITCODE -ne 0) {
        "[$(Get-Date -Format o)] claude exited with code $LASTEXITCODE" | Tee-Object $log -Append
    }
}

if ($NoEmail) {
    "[$(Get-Date -Format o)] email skipped (-NoEmail)" | Tee-Object $log -Append
    exit 0
}

if (-not (Test-Path $outFile)) {
    "[$(Get-Date -Format o)] ERROR: no output file at $outFile - nothing to deliver" | Tee-Object $log -Append
    exit 1
}

# Deterministic notification: card titles + rationales extracted from the archive.
$content = Get-Content $outFile -Raw
$titles = [regex]::Matches($content, '(?m)^### Card \d+:\s*(.+)$') | ForEach-Object { $_.Groups[1].Value.Trim() }
$rationales = [regex]::Matches($content, '(?m)^- \*\*Rationale\*\*:\s*(.+)$') | ForEach-Object { $_.Groups[1].Value.Trim() }

$subject = "Zettelkasten: " + ($titles ? ($titles -join " / ") : "suggestions for $today")
$lines = @("New card suggestions for $today", "")
for ($i = 0; $i -lt $titles.Count; $i++) {
    $lines += "Card $($i + 1): $($titles[$i])"
    if ($i -lt $rationales.Count) { $lines += $rationales[$i] }
    $lines += ""
}
$lines += "Full details: $outFile"
$body = $lines -join "`r`n"

& (Join-Path $env:USERPROFILE "Projects\mailbridge\.venv\Scripts\python.exe") (Join-Path $PSScriptRoot "send_email.py") `
    --subject $subject --body $body 2>&1 | Tee-Object $log -Append
"[$(Get-Date -Format o)] run complete" | Tee-Object $log -Append
