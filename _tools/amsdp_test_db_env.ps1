<#
.SYNOPSIS
    Prepares a PowerShell session to run the AMSDP backend suite from the
    Windows development workstation against a **dedicated PostgreSQL test
    database** on the Ubuntu host.

.DESCRIPTION
    `.clinerules` §13 states the rules and the runbook's Amendment A-1 holds the
    procedure; this script is the repeatable, safe way to apply both from
    Windows, which is the one thing the documented procedure did not cover.

    It sets the same environment the CI backend job sets (`AMSDP_DATABASE_URL`,
    `AMSDP_ENV=development`, `TZ=UTC`, `PYTHONPATH=backend`, and the three
    test-safety keys `AMSDP_TEST_MODE`/`AMSDP_TEST_TARGET`/`AMSDP_TEST_CONFIRM`),
    so a local run and a CI run differ only in where PostgreSQL lives.

    SAFETY, by construction:

    * The target database name must **end in `_test`**. `amsdp` (the
      development/demo database of record) and `amsdp_demo` therefore cannot be
      selected even by a typo, and neither can any name that has not been
      created for testing. The guard is a name contract, but it is checked
      before a credential is fetched, and the connected database is checked
      again from inside the server.
    * The password is read from the host over SSH into a process environment
      variable. It is never written to a file, never printed, never passed as an
      argument and never committed (§3, §12).
    * **Least privilege by default (GATE-TESTDB, 2026-12-11).** `-DbUser`
      defaults to `amsdp_test_runner`, a role created for this purpose that is
      `NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS` and holds only DML on
      `amsdp_test`. Its password lives on the host, outside the repository, at
      `~/.config/amsdp/test_runner_password` (mode 600). `-DbUser amsdp` still
      works as an explicit, documented fallback that reads the host `.env`
      `POSTGRES_PASSWORD` — it is never the default, because that role owns the
      application database.
    * Nothing is created, dropped or seeded. This script prepares environment
      variables; the caller decides what to run. `-Migrate` only ever applies
      the forward-only chain to the dedicated test database.

.PARAMETER Database
    Target test database. Must match `amsdp*_test`.

.PARAMETER Migrate
    Run `alembic upgrade head` against the target before returning.

.PARAMETER Verify
    Open a connection and print the database name and Alembic revision, so the
    target is proven rather than assumed.

.EXAMPLE
    cd E:\amsdp\backend
    . ..\_tools\amsdp_test_db_env.ps1 -Migrate -Verify
    python -m pytest -q --tb=line

.NOTES
    Exit code 0 on success. Any guard failure throws before a credential is read.
#>
[CmdletBinding()]
param(
    [string]$SshUser    = 'shomonrobie',
    [string]$SshHost    = '192.168.68.108',
    [string]$RemoteRepo = '/home/shomonrobie/amsdp',
    [string]$Database   = 'amsdp_test',
    [int]   $Port       = 5433,
    [string]$DbUser     = 'amsdp_test_runner',
    [switch]$Migrate,
    [switch]$Verify
)

Set-StrictMode -Version Latest

# Native commands write to stderr routinely (alembic logs, pytest warnings,
# psql notices). With ErrorActionPreference=Stop PowerShell turns the first such
# line into a terminating NativeCommandError and aborts the script mid-flight, so
# every native call is run with 'Continue' and its exit code is checked
# explicitly instead. `throw` is still terminating, which is what the guards use.
$ErrorActionPreference = 'Continue'

function Assert-TestDatabaseName {
    param([string]$Name)

    # Protected by name, explicitly and first: the development/demo database of
    # record and the demo database (§13.5) can never be selected.
    if ($Name -in @('amsdp', 'amsdp_demo', 'postgres', 'template0', 'template1')) {
        throw "REFUSED: '$Name' is a protected database. This script only targets a dedicated test database."
    }
    if ($Name -notmatch '^amsdp[A-Za-z0-9_]*_test$') {
        throw "REFUSED: '$Name' does not match the dedicated-test-database contract (amsdp*_test). " +
              "Create an approved test database first; do not point the suite at the application database (§13.5)."
    }
}

function Get-HostPostgresPassword {
    param([string]$User, [string]$HostName, [string]$Repo, [string]$Role)

    # Two credential sources, chosen by the role — never by convenience:
    #   amsdp             -> the host's gitignored .env, POSTGRES_PASSWORD
    #   amsdp_test_runner -> the host-only role password file (mode 600)
    # Neither value is written to a file on Windows, printed or committed.
    if ($Role -eq 'amsdp') {
        $remoteCmd = "grep ^POSTGRES_PASSWORD= $Repo/.env # absorbs PowerShell's CRLF"
        $strip = '^POSTGRES_PASSWORD='
        $where = "$Repo/.env on $HostName"
    }
    else {
        # Single quotes on purpose: $HOME must reach bash unexpanded.
        $remoteCmd = 'cat "$HOME/.config/amsdp/test_runner_password" # absorbs CRLF'
        $strip = '^$'
        $where = "the host-only password file for role '$Role' on $HostName"
    }

    # The value is captured into a variable and returned; it is never echoed.
    # `bash -s` over stdin avoids PowerShell's native-argument quoting, which
    # mangles quotes inside `ssh` command strings. The remote command therefore
    # contains no double quotes at all.
    #
    # PowerShell terminates every line it writes to a native command's stdin with
    # CRLF (proven with `od -c`), so bash would otherwise receive the file name
    # as ".../.env\r" and grep would fail with "No such file or directory". The
    # trailing comment is not decoration: it absorbs the CR, and a comment does
    # not change grep's exit status.

    $previous = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        $lines = ($remoteCmd | ssh -o BatchMode=yes -o ConnectTimeout=10 "$User@$HostName" 'bash -s' 2>&1)
        $code = $LASTEXITCODE
    }
    finally {
        $ErrorActionPreference = $previous
    }

    if ($code -ne 0 -or -not $lines) {
        throw "Could not read the credential from $where (ssh exit $code)."
    }
    $value = ($lines | Select-Object -First 1) -replace $strip, ''
    $value = $value.Trim().Trim('"').Trim("'")
    if (-not $value) { throw "The credential read from $where is empty." }
    return $value
}

Assert-TestDatabaseName -Name $Database

$password = Get-HostPostgresPassword -User $SshUser -HostName $SshHost -Repo $RemoteRepo -Role $DbUser

$encoded = [uri]::EscapeDataString($password)
$env:POSTGRES_PASSWORD = $password
$env:AMSDP_DATABASE_URL = "postgresql+psycopg2://${DbUser}:${encoded}@${SshHost}:${Port}/${Database}"
$env:AMSDP_DB_HOST     = $SshHost
$env:AMSDP_DB_PORT     = [string]$Port
$env:AMSDP_DB_NAME     = $Database
$env:AMSDP_ENV         = 'development'
$env:TZ                = 'UTC'
$env:PYTHONPATH        = 'backend'
$env:AMSDP_TEST_DB_USER = $DbUser

# Test-safety keys (approval A-3, F-5/F-7).  The suite's destructive modules
# refuse to run without all three, and backend/conftest.py refuses the whole
# session before the first test when they are missing or disagree.  They are
# derived from what this script has just chosen, so the operator never retypes the
# DSN and the two location keys cannot drift apart.  AMSDP_TEST_TARGET carries no
# password and is the same string common.test_safety derives from the URL above.
$env:AMSDP_TEST_MODE    = 'destructive'
$env:AMSDP_TEST_TARGET  = "postgresql://${DbUser}@${SshHost}:${Port}/${Database}"
$env:AMSDP_TEST_CONFIRM = $Database

Write-Host "AMSDP test environment prepared:" -ForegroundColor Green
Write-Host "  database : $Database (dedicated test database)"
Write-Host "  host     : ${SshHost}:${Port} (Ubuntu PostgreSQL, reached over TCP)"
Write-Host "  user     : $DbUser (password read from the host .env; not printed)"
Write-Host "  safety   : AMSDP_TEST_MODE=$($env:AMSDP_TEST_MODE) target and confirm set (no password in either)"
Write-Host "  CI parity: AMSDP_ENV=development TZ=UTC PYTHONPATH=backend"

function Invoke-TargetProbe {
    # Prove the target from inside the connection, not from the variable.
    $probe = @'
import os
import sys

import psycopg2

expected = os.environ["AMSDP_DB_NAME"]
conn = psycopg2.connect(
    host=os.environ["AMSDP_DB_HOST"],
    port=int(os.environ["AMSDP_DB_PORT"]),
    dbname=expected,
    user=os.environ["AMSDP_TEST_DB_USER"],
    password=os.environ["POSTGRES_PASSWORD"],
    connect_timeout=10,
)
with conn, conn.cursor() as cur:
    cur.execute("select current_database(), current_user")
    actual, role = cur.fetchone()
    if actual != expected:
        print("REFUSED: connected to {0!r}, expected {1!r}".format(actual, expected))
        sys.exit(2)
    cur.execute("select version_num from alembic_version")
    row = cur.fetchone()
    print("connected database = {0}; role = {1}; alembic revision = {2}".format(
        actual, role, row[0] if row else "<none>"))
    cur.execute("select rolsuper, rolcreatedb, rolcreaterole from pg_roles "
                "where rolname = current_user")
    supers = cur.fetchone()
    if supers and any(supers):
        print("REFUSED: role {0!r} is superuser/createdb/createrole "
              "{1!r} — not a least-privilege test role".format(role, supers))
        sys.exit(3)
    print("least-privilege check: role {0} holds no superuser/createdb/createrole".format(role))
'@
    $probeFile = Join-Path ([System.IO.Path]::GetTempPath()) 'amsdp_test_db_probe.py'
    Set-Content -LiteralPath $probeFile -Value $probe -Encoding UTF8
    python $probeFile
    if ($LASTEXITCODE -ne 0) { throw "Target probe failed (exit $LASTEXITCODE)." }
}

if ($Verify) { Invoke-TargetProbe }

if ($Migrate) {
    Write-Host "Applying the forward-only Alembic chain to $Database ..." -ForegroundColor Yellow
    alembic upgrade head
    if ($LASTEXITCODE -ne 0) { throw "alembic upgrade head failed (exit $LASTEXITCODE)." }
    Invoke-TargetProbe
}
