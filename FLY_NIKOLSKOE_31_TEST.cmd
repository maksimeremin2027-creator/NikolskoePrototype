@echo off
setlocal
set "UE=C:\Users\admin\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe"
set "ROOT=%~dp0"
set "PY=%ROOT:\=/%Tools/Survey31/fly.py"
if not exist "%UE%" (
  echo Unreal Engine 5.9 not found.
  pause
  exit /b 1
)
if not exist "%ROOT%Content\Nikolskoe\Maps\Lvl_Nikolskoe_Survey31.umap" (
  echo Survey31 test map not found.
  pause
  exit /b 1
)
if not exist "%ROOT%Tools\Survey31\fly.py" (
  echo Survey31 controls not found.
  pause
  exit /b 1
)
start "Nikolskoe Survey31" "%UE%" "%ROOT%NikolskoePrototype.uproject" /Game/Nikolskoe/Maps/Lvl_Nikolskoe_Survey31?game=/Script/Engine.GameModeBase -game -dx11 -windowed -ResX=1490 -ResY=906 -ForceRes -NoSplash -NoP4 -ExecutePythonScript="%PY%" -ModelContextProtocolPort=8031 -log=Survey31_UserTest.log
endlocal
