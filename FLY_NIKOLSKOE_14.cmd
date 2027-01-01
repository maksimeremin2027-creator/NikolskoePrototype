@echo off
setlocal
set "UE=C:\Users\admin\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe"
if not exist "%UE%" (
  echo Unreal Engine 5.9 not found.
  pause
  exit /b 1
)
set "RUNMODE="
if /I "%~1"=="--check" set "RUNMODE=-RenderOffscreen -Unattended -NoSound -NoCrashDialog -FlightQA -log=TestFlight14.log"
if /I "%~1"=="--gallery" set "RUNMODE=-RenderOffscreen -Unattended -NoSound -NoCrashDialog -HouseGallery -log=HouseGallery14.log"
start "Nikolskoe Flight14" "%UE%" "%~dp0NikolskoePrototype.uproject" /Game/Nikolskoe/Maps/Lvl_Nikolskoe_Flight14?game=/Script/Engine.GameModeBase -game -dx11 -windowed -ResX=1280 -ResY=720 -NoSplash -NoP4 -ExecutePythonScript="%~dp0Tools\Flight14\fly.py" %RUNMODE%


