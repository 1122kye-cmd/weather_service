# 오늘 날씨 검색 웹 페이지

사용자가 위치를 입력하면 Open-Meteo에서 오늘 시간별 날씨를 가져오고, Matplotlib으로 만든 기온 그래프를 웹 페이지에 표시합니다.

## Vercel 배포 구성

- `index.html`: Vercel에서 정적으로 제공되는 웹 페이지
- `api/weather.py`: Vercel Python Serverless Function
- `open_meteo_hourly_today.py`: Open-Meteo 날씨 데이터를 가져오는 공용 코드
- `requirements.txt`: Vercel이 설치할 Python 패키지 목록
- `vercel.json`: Vercel 함수 설정

## 로컬에서 Vercel 방식으로 실행

Vercel CLI가 없다면 먼저 설치합니다.

```powershell
npm install -g vercel
```

프로젝트 폴더에서 3001번 포트로 실행합니다.

```powershell
vercel dev --listen 3001
```

브라우저에서 아래 주소를 엽니다.

```text
http://localhost:3001
```

검색창에 `서울`, `Busan`, `Tokyo` 같은 위치를 입력하면 `/api/weather` 서버리스 함수가 날씨 데이터를 가져와 그래프와 표를 표시합니다.

## Python 로컬 서버로 실행

Vercel CLI 없이 기존 Python 서버로도 3001번 포트에서 실행할 수 있습니다.

```powershell
python .\weather_web.py
```

또는 `run_weather_web.bat` 파일을 더블클릭합니다.

```text
http://127.0.0.1:3001
```

웹 페이지를 사용하는 동안 실행 중인 터미널 창을 닫으면 안 됩니다. 터미널이 닫히면 서버도 종료됩니다.

## Vercel에 배포

Vercel 계정에 로그인합니다.

```powershell
vercel login
```

배포합니다.

```powershell
vercel
```

운영 배포가 필요하면 아래 명령을 사용합니다.

```powershell
vercel --prod
```

## 참고

Vercel 배포에서는 `index.html`과 `api/weather.py`가 사용됩니다. `weather_web.py`와 `run_weather_web.bat`는 로컬 테스트용입니다.
