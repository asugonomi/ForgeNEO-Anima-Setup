@echo off
setlocal DisableDelayedExpansion
chcp 65001 >nul
title ForgeNEO Anima Setup v1.4.10
set "PSModulePath=%SystemRoot%\System32\WindowsPowerShell\v1.0\Modules"
set "PYTHONHOME="
set "PYTHONPATH="
set "PYTHONNOUSERSITE=1"
set "PYTHONUTF8=1"
set "FORGENEO_PARENT=%~dp0"
set "EXPECTED=9f00f4fa0d259334ecd923ba4d18e33bc47285d7be185a88e5fe0de10cf2ebee"
set "CPU_ARG="
if /i "%~1"=="--cpu" set "CPU_ARG=--cpu"
if /i "%~2"=="--cpu" set "CPU_ARG=--cpu"
echo ForgeNEO Anima v1.4.10  "%FORGENEO_PARENT%ForgeNEO-Anima"
powershell.exe -NoLogo -NoProfile -NonInteractive -Command "$ErrorActionPreference='Stop'; if(-not [Environment]::Is64BitOperatingSystem -or $env:PROCESSOR_ARCHITECTURE -eq 'ARM64' -or $env:PROCESSOR_ARCHITEW6432 -eq 'ARM64'){throw 'Windows x64 required'}; $p=$env:FORGENEO_PARENT;$root=Join-Path $p 'ForgeNEO-Anima';$stage=Join-Path $p ('.ForgeNEO-stage-'+[guid]::NewGuid());$url='https://github.com/asugonomi/ForgeNEO-Anima-Setup/releases/download/v1.4.10/setup.zip';$zip=Join-Path $p 'setup.zip';$local=Test-Path -LiteralPath $zip;try{if(!$local){$zip=$stage+'.zip'; & curl.exe -fLsS --retry 3 --connect-timeout 20 --proto '=https' --proto-redir '=https' -o $zip $url; if($LASTEXITCODE){throw 'setup.zip download failed'}};$alg=[Security.Cryptography.SHA256]::Create();$stream=[IO.File]::OpenRead($zip);try{$hash=[BitConverter]::ToString($alg.ComputeHash($stream)).Replace('-','')}finally{$stream.Dispose();$alg.Dispose()};if($hash -ne $env:EXPECTED){throw 'setup.zip SHA-256 mismatch. Check the BAT and ZIP version.'};[void][IO.Directory]::CreateDirectory($stage); & tar.exe -xf $zip -C $stage; if($LASTEXITCODE){throw 'setup.zip extraction failed'}; & (Join-Path $stage 'python\python.exe') -E -s -B -X utf8 -u (Join-Path $stage 'upgrade_setup.py') $root $env:CPU_ARG; if($LASTEXITCODE){throw 'See ForgeNEO-Anima\logs'}} finally{if([IO.Directory]::Exists($stage)){[IO.Directory]::Delete($stage,$true)};if(!$local -and (Test-Path -LiteralPath $zip)){Remove-Item -LiteralPath $zip -Force}}"
set "RESULT=%ERRORLEVEL%"
if not "%RESULT%"=="0" echo セットアップ未完了。ログと上のエラーを確認してください。
if /i not "%~1"=="--no-pause" if /i not "%~2"=="--no-pause" pause
exit /b %RESULT%


