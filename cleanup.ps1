# SWEETY CLEANUP SCRIPT
Write-Host "Starting cleanup..." -ForegroundColor Green

# Go to backend folder
cd C:\Users\VICTUS\Desktop\Sweety\backend

# Backup
$backupDir = "..\backup_before_cleanup_$(Get-Date -Format 'yyyyMMdd_HHmmss')"
New-Item -ItemType Directory -Path $backupDir -Force | Out-Null
Copy-Item -Path "*.py" -Destination $backupDir -Force
Write-Host "Backup created at $backupDir" -ForegroundColor Green

# Delete v2 files
Remove-Item sweety_v2.py, sweety_v2_standalone.py, sweety_master.py, config_v2.py -ErrorAction SilentlyContinue
Remove-Item wakeword_sweety.py, tool_registry.py, tools_v2.py -ErrorAction SilentlyContinue
Remove-Item companion_mode.py, business_partner.py, project_manager.py -ErrorAction SilentlyContinue
Remove-Item semantic_memory.py, ai_fallback.py, file_intelligence.py -ErrorAction SilentlyContinue
Remove-Item session_report.py, crash_test.py, diagnostic.py -ErrorAction SilentlyContinue
Write-Host "v2 files deleted" -ForegroundColor Green

# Delete backup folders
Remove-Item -Path backend_backup -Recurse -Force -ErrorAction SilentlyContinue
Remove-Item -Path backend_backup_2026_06_07 -Recurse -Force -ErrorAction SilentlyContinue
Remove-Item -Path backup_day1 -Recurse -Force -ErrorAction SilentlyContinue
Write-Host "Old backups deleted" -ForegroundColor Green

# Fix brain.py
$brain = Get-Content brain.py -Raw
$brain = $brain -replace 'response\["message"\]\["content"\]', 'response.message.content'
Set-Content -Path brain.py -Value $brain -Force
Write-Host "brain.py fixed" -ForegroundColor Green

# Fix voice_sweety.py microphone
$voice = Get-Content voice_sweety.py -Raw
$voice = $voice -replace 'sr\.Microphone\(device_index=1\)', 'sr.Microphone()'
Set-Content -Path voice_sweety.py -Value $voice -Force
Write-Host "voice_sweety.py fixed" -ForegroundColor Green

# Fix config.py
$configContent = @"
# config.py
import os
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MEMORY_FILE = os.path.join(BASE_DIR, "memory.json")
"@
Set-Content -Path config.py -Value $configContent -Force
Write-Host "config.py fixed" -ForegroundColor Green

# Show what's left
Write-Host "`nFiles remaining:" -ForegroundColor Cyan
Get-ChildItem *.py | Select-Object Name, @{Name="SizeKB";Expression={[math]::Round($_.Length/1024,2)}} | Format-Table -AutoSize

Write-Host "`nDone! Now run: python voice_sweety.py" -ForegroundColor Green
Read-Host "Press Enter to exit"