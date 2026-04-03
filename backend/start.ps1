# 启动后端服务
Write-Host "启动AI学习助手后端服务..."
$env:FLASK_APP="app.main:app"
$env:FLASK_ENV="development"
python -m flask run --host=0.0.0.0 --port=8000
