param([ValidateSet('verify','analyze','fuzz','collect','replay-before')][string]$Task = 'verify')
$ErrorActionPreference = 'Stop'
$labRoot = Split-Path -Parent $PSScriptRoot
Push-Location (Join-Path $labRoot 'project')
try {
    switch ($Task) {
        'verify' { & ./mvn-local.ps1 -B verify }
        'analyze' {
            & ./mvn-local.ps1 -B -DskipTests compile spotbugs:spotbugs pmd:pmd
            if ($LASTEXITCODE -ne 0) { throw 'Application scan failed' }
            & ./mvn-local.ps1 -B -f ../test/defect-fixtures/pom.xml compile spotbugs:spotbugs pmd:pmd
            if ($LASTEXITCODE -ne 0) { throw 'Fixture scan failed' }
            & ./mvn-local.ps1 -B -f ../test/fixed-fixtures/pom.xml compile spotbugs:spotbugs pmd:pmd
        }
        'fuzz' {
            $oldFuzz = $env:JAZZER_FUZZ
            try {
                $env:JAZZER_FUZZ = '1'
                & ./mvn-local.ps1 -B '-Dtest=Lab4FuzzTest' '-DargLine=-XX:+EnableDynamicAgentLoading' surefire:test
            } finally { $env:JAZZER_FUZZ = $oldFuzz }
        }
        'collect' { python ../test/collect_evidence.py }
        'replay-before' {
            # Build a disposable baseline, preserving the repaired source tree.
            $replayRoot = Join-Path $labRoot 'test/baseline-replay'
            New-Item -ItemType Directory -Force $replayRoot | Out-Null
            Copy-Item pom.xml,checkstyle.xml,pmd-rules.xml -Destination $replayRoot
            Copy-Item src -Destination $replayRoot -Recurse -Force
            Copy-Item ../evidence/before/Geo.java,../evidence/before/MediaService.java -Destination "$replayRoot/src/main/java/edu/market" -Force
            & ./mvn-local.ps1 -B -f "$replayRoot/pom.xml" '-Dtest=Lab4RegressionTest,Lab4FuzzTest' test
            # A nonzero exit is expected: baseline defects should reproduce.
        }
    }
    exit $LASTEXITCODE
} finally { Pop-Location }
