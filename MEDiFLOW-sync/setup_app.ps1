# AI-Powered Patient Referral Management System - Setup Script
# Run this script to set up the application

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Patient Referral Management System Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check Python version
Write-Host "Checking Python installation..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} else {
    Write-Host "✗ Python not found. Please install Python 3.8 or higher" -ForegroundColor Red
    exit 1
}

# Create .env file if it doesn't exist
Write-Host ""
Write-Host "Checking .env file..." -ForegroundColor Yellow
if (-not (Test-Path ".env")) {
    Write-Host "Creating .env file from template..." -ForegroundColor Yellow
    Copy-Item ".env.example" ".env"
    Write-Host "✓ .env file created" -ForegroundColor Green
    Write-Host ""
    Write-Host "⚠️  IMPORTANT: Please edit .env file and add your GROQ_API_KEY" -ForegroundColor Yellow
    Write-Host "   Get your free API key from: https://console.groq.com" -ForegroundColor Yellow
    Write-Host ""
} else {
    Write-Host "✓ .env file exists" -ForegroundColor Green
}

# Install Python dependencies
Write-Host ""
Write-Host "Installing Python dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt --upgrade

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Dependencies installed successfully" -ForegroundColor Green
} else {
    Write-Host "✗ Failed to install dependencies" -ForegroundColor Red
    exit 1
}

# Check Tesseract OCR
Write-Host ""
Write-Host "Checking Tesseract OCR..." -ForegroundColor Yellow
$tesseractPath = "C:\Program Files\Tesseract-OCR\tesseract.exe"
if (Test-Path $tesseractPath) {
    Write-Host "✓ Tesseract OCR found" -ForegroundColor Green
} else {
    Write-Host "⚠️  Tesseract OCR not found at default location" -ForegroundColor Yellow
    Write-Host "   Please install from: https://github.com/UB-Mannheim/tesseract/wiki" -ForegroundColor Yellow
    Write-Host "   Or update TESSERACT_PATH in .env file if installed elsewhere" -ForegroundColor Yellow
}

# Initialize database
Write-Host ""
Write-Host "Initializing database with sample data..." -ForegroundColor Yellow
python app/utils/init_data.py

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Database initialized successfully" -ForegroundColor Green
} else {
    Write-Host "⚠️  Database initialization had issues (this may be normal if already initialized)" -ForegroundColor Yellow
}

# Summary
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Setup Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Make sure you have added your GROQ_API_KEY to .env file" -ForegroundColor White
Write-Host "2. Run the application with: streamlit run app/main.py" -ForegroundColor White
Write-Host ""
Write-Host "Demo credentials:" -ForegroundColor Yellow
Write-Host "  Doctor:       doctor1 / doctor123" -ForegroundColor White
Write-Host "  PG Resident:  resident1 / resident123" -ForegroundColor White
Write-Host "  Nurse:        nurse1 / nurse123" -ForegroundColor White
Write-Host "  Dept Head:    depthead1 / head123" -ForegroundColor White
Write-Host ""
Write-Host "For more information, see README_APP.md" -ForegroundColor Cyan
Write-Host ""

# Ask if user wants to start the app
$response = Read-Host "Would you like to start the application now? (Y/N)"
if ($response -eq "Y" -or $response -eq "y") {
    Write-Host ""
    Write-Host "Starting application..." -ForegroundColor Green
    streamlit run app/main.py
}
