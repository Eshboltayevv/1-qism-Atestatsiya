@echo off
cd /d "%~dp0"
for %%F in (app\index.html app\app.js app\style.css app\data.js app\katex\katex.min.js app\katex\katex.min.css) do if not exist "%%F" (
  echo Fayl topilmadi: %%F
  echo ZIP arxivni to'liq oching va qayta urinib ko'ring.
  pause
  exit /b 1
)
powershell -NoProfile -Command "$s=(New-Object -ComObject WScript.Shell).CreateShortcut([Environment]::GetFolderPath('Desktop')+'\Misol yechimi.lnk');$s.TargetPath=(Resolve-Path 'app\index.html').Path;$s.Save()"
if errorlevel 1 (echo Yorliq yaratilmadi. ISHGA_TUSHIRISH.bat faylidan foydalaning.) else (echo Tayyor. Ish stolida "Misol yechimi" yorlig'i paydo bo'ldi.)
pause
