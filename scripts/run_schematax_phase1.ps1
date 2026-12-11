param(
    [Parameter(Mandatory)]
    [ValidateSet('qwen3-1.7b', 'qwen3-4b', 'qwen3-8b')]
    [string] $ModelLabel,
    [Parameter(Mandatory)]
    [ValidateSet('Smoke', 'Gsm8k', 'OtherTasks', 'Full')]
    [string] $Stage,
    [string] $StorageRoot = 'K:\My Work\Json-Field-Order\phase1',
    [string] $BaseUrl = 'http://127.0.0.1:8129/v1'
)

$ErrorActionPreference = 'Stop'
$checkout = Join-Path $StorageRoot 'SchemaTax'
$client = Join-Path $StorageRoot '.venv\Scripts\python.exe'
$records = Join-Path $StorageRoot 'records'
$audit = Join-Path $PSScriptRoot 'audit_schematax_journal.py'
$upstreamCommit = '6fb4590d4226adbf198794d703ff6163f8271d2c'

$actualCommit = git -C $checkout rev-parse HEAD
if ($LASTEXITCODE -ne 0 -or $actualCommit -ne $upstreamCommit) {
    throw "Expected the SchemaTax checkout at $upstreamCommit."
}
git -C $checkout diff --quiet HEAD --
if ($LASTEXITCODE -ne 0) {
    throw 'Tracked files in the SchemaTax checkout must match the pinned commit.'
}
if (-not (Test-Path -LiteralPath (Join-Path $records 'dataset-manifest.json') -PathType Leaf)) {
    throw 'The verified dataset manifest is required for this run.'
}

$models = Invoke-RestMethod -Uri "$($BaseUrl.TrimEnd('/'))/models" -TimeoutSec 10
$servedModel = $models.data | Where-Object { $_.id -eq 'local' }
if (-not $servedModel -or $servedModel.root -notmatch "(^|[/\\])$([regex]::Escape($ModelLabel))[/\\]?$") {
    throw "The endpoint must serve $ModelLabel with the model ID local."
}

$stages = @{
    Smoke = @{ Tasks = @('gsm8k'); Items = 30; Suffix = 'smoke' }
    Gsm8k = @{ Tasks = @('gsm8k'); Items = 300; Suffix = '300' }
    OtherTasks = @{ Tasks = @('agnews', 'conll'); Items = 300; Suffix = '300' }
    Full = @{ Tasks = @('gsm8k', 'agnews', 'conll'); Items = 300; Suffix = '300' }
}
$run = $stages[$Stage]
$label = "local-$ModelLabel-$($run.Suffix)"
$journal = Join-Path $checkout "results\$label.jsonl"
$reference = Join-Path $checkout "results\$ModelLabel.jsonl"
$auditOutput = Join-Path $records "$label-$($Stage.ToLowerInvariant())-audit.json"
$runLog = Join-Path $records "$label-$($Stage.ToLowerInvariant())-client.log"
$lockPath = Join-Path $records "$label.lock"
$env:HF_HOME = Join-Path $StorageRoot 'hf-data-cache'
$env:HF_HUB_OFFLINE = '1'
$env:HF_DATASETS_OFFLINE = '1'
$env:PYTHONUNBUFFERED = '1'

$lock = $null
Push-Location -LiteralPath $checkout
try {
    try {
        $lock = [IO.File]::Open($lockPath, 'OpenOrCreate', 'ReadWrite', 'None')
    }
    catch [IO.IOException] {
        throw "Could not acquire the journal lock at $lockPath. Check for another active run."
    }
    if ($Stage -eq 'OtherTasks') {
        & $client $audit $journal --tasks gsm8k --reference $reference --output (Join-Path $records "$label-gsm8k-audit.json")
        if ($LASTEXITCODE -ne 0) { throw 'Complete the 300-item GSM8K run before appending the other tasks.' }
    }
    & $client -m schematax.run --label $label --base-url $BaseUrl --model local --tasks ($run.Tasks -join ',') --n $run.Items --batch 32 --duty 0.5 2>&1 |
        Tee-Object -FilePath $runLog -Append
    if ($LASTEXITCODE -ne 0) { throw "SchemaTax failed. See $runLog and the server log." }

    $auditTasks = $run.Tasks
    if ($Stage -eq 'OtherTasks') { $auditTasks = $stages.Full.Tasks }
    $auditParams = @($journal, '--items', $run.Items, '--output', $auditOutput, '--tasks') + $auditTasks
    if ($Stage -ne 'Smoke') { $auditParams += @('--reference', $reference) }
    & $client $audit @auditParams
    if ($LASTEXITCODE -ne 0) { throw "Journal audit failed for $journal." }

    $summary = Get-Content -LiteralPath $auditOutput -Raw | ConvertFrom-Json
    foreach ($condition in $summary.conditions.PSObject.Properties) {
        $counts = $condition.Value
        if ($counts.PSObject.Properties.Name -contains 'completed_order_checks') {
            if ($counts.completed_order_checks -eq 0 -or $counts.key_order_mismatches.Count -gt 0) {
                throw "Raw JSON order check failed for $($condition.Name). See $auditOutput."
            }
        }
    }
    & $client -m schematax.analyze $journal --json (Join-Path $records "$label-summary.json")
    if ($LASTEXITCODE -ne 0) { throw "Upstream analysis failed for $journal." }
    Write-Output "Journal: $journal"
    Write-Output "Audit: $auditOutput"
}
finally {
    if ($lock) { $lock.Dispose() }
    Pop-Location
}
