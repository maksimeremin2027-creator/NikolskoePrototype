@echo off
setlocal
set "UE=C:\Users\admin\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe"
if not exist "%UE%" (
  echo Unreal Engine 5.9 not found.
  pause
  exit /b 1
)
start "Nikolskoe Prototype" "%UE%" "%~dp0NikolskoePrototype.uproject" /Game/Nikolskoe/Maps/Lvl_Nikolskoe -game -dx11 -windowed -ResX=1280 -ResY=720 -NoSplash