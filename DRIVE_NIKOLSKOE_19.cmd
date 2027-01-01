@echo off
setlocal
rem Verified local driving candidate; physical bridge traversal not yet validated.
set "UE=C:\Users\admin\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe"
set "MAP=Lvl_Nikolskoe_Drive19"
set "EXPECTED_SHA=7881A3DAE33E1E8A08A70EF6B70DCDE9493721088975C4036CC992AAB18E7EC0"
if not exist "%UE%" exit /b 1
if not exist "%~dp0Content\Nikolskoe\Maps\%MAP%.umap" exit /b 1
set "DRIVE_MAP_FILE=%~dp0Content\Nikolskoe\Maps\%MAP%.umap"
powershell.exe -NoProfile -Command "$ErrorActionPreference='Stop'; $f=[IO.File]::OpenRead($env:DRIVE_MAP_FILE); try{$a=[Security.Cryptography.SHA256]::Create();try{$h=[BitConverter]::ToString($a.ComputeHash($f)).Replace('-','')}finally{$a.Dispose()}}finally{$f.Dispose()}; if($h -ine $env:EXPECTED_SHA){Write-Error 'Drive map hash mismatch; refusing launch';exit 1}"
if errorlevel 1 exit /b 1
if /i "%~1"=="--verify" (echo DRIVE19 MAP SHA VERIFIED& exit /b 0)
start "Nikolskoe Drive19" "%UE%" "%~dp0NikolskoePrototype.uproject" /Game/Nikolskoe/Maps/%MAP%?game=/Game/Nikolskoe/Blueprints/BP_NikolskoeGameMode.BP_NikolskoeGameMode_C -game -dx11 -windowed -ResX=1280 -ResY=720 -NoSplash -NoP4
