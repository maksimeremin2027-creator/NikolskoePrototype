@echo off
setlocal
set "UE=C:\Users\admin\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe"
set "ROOT=%~dp0"
set "PY=%ROOT:\=/%Tools/Flight26/fly.py"
if not exist "%UE%" (
  echo Unreal Engine 5.9 not found.
  pause
  exit /b 1
)
if not exist "%ROOT%Content\Nikolskoe\Maps\Lvl_Nikolskoe_Flight26.umap" (
  echo Flight26 test map not found.
  pause
  exit /b 1
)
if not exist "%ROOT%Tools\Flight26\fly.py" (
  echo Flight26 controls not found.
  pause
  exit /b 1
)
start "Nikolskoe Flight26 TEST" "%UE%" "%ROOT%NikolskoePrototype.uproject" /Game/Nikolskoe/Maps/Lvl_Nikolskoe_Flight26?game=/Script/Engine.GameModeBase -game -dx11 -windowed -ResX=1920 -ResY=1080 -ForceRes -NoSplash -NoP4 -ExecutePythonScript="%PY%" -log=Flight26_UserTest.log
endlocal
