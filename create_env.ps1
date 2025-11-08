# PowerShell script to create .env file
# Run this script to create your .env file

$envContent = @"
# Google Gemini API Key
# Get your API key from: https://makersuite.google.com/app/apikey
GOOGLE_API_KEY=your_api_key_here
"@

$envPath = Join-Path $PSScriptRoot ".env"

if (Test-Path $envPath) {
    Write-Host "⚠️  .env file already exists at: $envPath" -ForegroundColor Yellow
    $response = Read-Host "Do you want to overwrite it? (y/n)"
    if ($response -ne 'y') {
        Write-Host "❌ Cancelled. .env file not modified." -ForegroundColor Red
        exit
    }
}

$envContent | Out-File -FilePath $envPath -Encoding UTF8 -NoNewline
Write-Host "✅ Created .env file at: $envPath" -ForegroundColor Green
Write-Host ""
Write-Host "📝 Next steps:" -ForegroundColor Cyan
Write-Host "1. Get your Google Gemini API key from: https://makersuite.google.com/app/apikey"
Write-Host "2. Open the .env file and replace 'your_api_key_here' with your actual API key"
Write-Host "3. Save the file"
Write-Host "4. Run main.py again"
