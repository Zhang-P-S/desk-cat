$ErrorActionPreference = "Stop"

python -m pip install -r requirements.txt
python -m PyInstaller `
  --noconfirm `
  --clean `
  --onefile `
  --windowed `
  --exclude-module numpy `
  --exclude-module scipy `
  --exclude-module pandas `
  --exclude-module matplotlib `
  --exclude-module psutil `
  --exclude-module IPython `
  --exclude-module jupyter `
  --add-data "assets/sounds/mavis_meow.mp3;assets/sounds" `
  --add-data "assets/startup/loading_cat.png;assets/startup" `
  --add-data "assets/candidate_packs;assets/candidate_packs" `
  --name DeskCat `
  src/desk_cat.py

if ($LASTEXITCODE -ne 0) {
  throw "PyInstaller failed. If DeskCat.exe is open, close it and run this script again."
}

Write-Host "Build complete: dist\DeskCat.exe"
