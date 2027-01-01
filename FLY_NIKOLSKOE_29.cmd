@echo off
setlocal
set "UE=C:\Users\admin\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe"
set "ROOT=%~dp0"
set "PY=%ROOT:\=/%Tools/Survey29/fly.py"
if not exist "%UE%" (
  echo Unreal Engine 5.9 not found.
  pause
  exit /b 1
)
if not exist "%ROOT%Content\Nikolskoe\Maps\Lvl_Nikolskoe_Survey29.umap" (
  echo Survey29 test map not found.
  pause
  exit /b 1
)
if not exist "%ROOT%Tools\Survey29\fly.py" (
  echo Survey29 controls not found.
  pause
  exit /b 1
)
start "Nikolskoe Survey29" "%UE%" "%ROOT%NikolskoePrototype.uproject" /Game/Nikolskoe/Maps/Lvl_Nikolskoe_Survey29?game=/Script/Engine.GameModeBase -game -dx11 -windowed -ResX=1490 -ResY=906 -ForceRes -NoSplash -NoP4 -ExecutePythonScript="%PY%" -ModelContextProtocolPort=8029 -log=Survey29_UserTest.log
endlocal
