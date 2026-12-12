@echo off
color 0a

echo.
echo   ______    __                            __      __
echo  /      \  /  |                          /  |    /  |
echo /$$$$$$  |_$$ |_     ______    ______   _$$ |_   $$/  _______   _______    ______
echo $$ \__$$// $$   |   /      \  /      \ / $$   |  /  |/       \ /       \  /      \
echo $$      \$$$$$$/    $$$$$$  |/$$$$$$  |$$$$$$/   $$ |$$$$$$$  |$$$$$$$  |/$$$$$$  |
echo  $$$$$$  | $$ | __  /    $$ |$$ |  $$/   $$ | __ $$ |$$ |  $$ |$$ |  $$ |$$ |  $$ |
echo /  \__$$ | $$ |/  |/$$$$$$$ |$$ |        $$ |/  |$$ |$$ |  $$ |$$ |  $$ |$$ \__$$ |
echo $$    $$/  $$  $$/ $$    $$ |$$ |        $$  $$/ $$ |$$ |  $$ |$$ |  $$ |$$    $$ |
echo  $$$$$$/    $$$$/   $$$$$$$/ $$/          $$$$/  $$/ $$/   $$/ $$/   $$/  $$$$$$$ |
echo                                                                          /  \__$$ |
echo                                                                          $$    $$/
echo                                                                           $$$$$$/
echo.

echo [###.......]
timeout /t 2 >nul
echo [######....]
timeout /t 2 >nul
echo [##########] Tamamlandi!

if exist "fixinst.py" (
    python fixinst.py
) else (
    echo HATA: fixinst.py ayni klasorde bulunamadi!
)

pause