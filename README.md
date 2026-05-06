# 📈 자산관리 데스크톱 앱 (Asset Management Dashboard)

파이썬(Python) 기반의 모던 데스크톱 자산관리 프로그램입니다. 다수의 포트폴리오를 관리하고 실시간 환율 및 한국/미국 주식 시세를 연동하여 리밸런싱과 자산 배분을 도와줍니다. 
이 프로그램은 구글 스프레드시트를 실시간 데이터베이스로 사용하여, 기기가 바뀌어도 데이터가 완벽하게 동기화됩니다.

---

## 🎯 주요 기능

1. **포트폴리오 생성**: 여러 개의 목적별 포트폴리오(예: 배당용, 기술주용 등)를 만들고 6개월/1년 단위 리밸런싱 주기를 설정할 수 있습니다.
2. **종목 검색 및 추가**: 티커나 종목명(예: `AAPL`, `TIGER`)을 검색하여 실시간 시세 연동 종목을 쉽게 추가할 수 있습니다.
3. **매수 / 배당 기록**: 
   * 한국 주식은 원화, 미국 주식은 달러 또는 원화로 기록 가능합니다.
   * 배당금은 투자 자산 합계와 분리되어 **순수 배당 수익 누적액**으로 별도 관리됩니다.
4. **리밸런싱 도우미**: 투자할 금액을 입력하면, 설정한 '목표 비율'에 도달하기 위해 어떤 종목을 얼마나 매수/매도해야 하는지 자동으로 계산해 줍니다.
5. **구글 시트 연동**: 사용자의 구글 드라이브 최상단에 `자산관리_DB` 시트를 자동 생성하여, 모든 데이터를 안전하게 클라우드에 보관합니다.

---

## 📦 데스크톱 앱 빌드 가이드 (A to Z)

소스 코드를 다운로드 받아 파이썬 설치부터 클릭만으로 실행되는 프로그램(`.exe` 또는 `.app`)으로 만드는 전체 과정입니다. **자신의 운영체제(Windows 또는 Mac)에 맞는 가이드를 따라 진행해 주세요.**

> ⚠️ **필수 준비물**: 구글 클라우드 콘솔에서 발급받은 `client_secret.json` 파일이 프로젝트 폴더 안에 있어야 합니다.

### 🪟 1. 윈도우(Windows) 빌드 가이드

**1단계: 파이썬(Python) 설치**
1. [파이썬 공식 홈페이지(python.org)](https://www.python.org/downloads/windows/)에 접속하여 최신 버전의 파이썬 설치 파일을 다운로드합니다.
2. 다운로드한 설치 파일을 실행합니다.
3. **중요**: 설치 첫 화면 아래쪽에 있는 **`Add Python 3.x to PATH` 체크박스를 반드시 체크**한 후 `Install Now`를 누릅니다.

**2단계: 가상환경 생성 및 패키지 설치**
1. `명령 프롬프트(CMD)` 또는 `PowerShell`을 엽니다.
2. 소스 코드가 있는 폴더로 이동합니다. (예: `cd C:\Users\이름\Desktop\자산관리`)
3. 가상환경을 생성하고 활성화합니다.
   ```cmd
   python -m venv venv
   venv\Scripts\activate
   ```
   *(좌측에 `(venv)`가 표시되면 성공입니다.)*
4. 필수 라이브러리를 설치합니다.
   ```cmd
   pip install -r requirements.txt
   pip install pyinstaller
   ```

**3단계: 프로그램 빌드 (.exe 만들기)**
1. 가상환경이 켜진 상태에서 아래 빌드 명령어를 그대로 복사해서 붙여넣습니다. (구분자가 `;` 인 것에 주의하세요)
   ```cmd
   pyinstaller --noconfirm --onedir --windowed --console --add-data "templates;templates" --add-data "static;static" --add-data "client_secret.json;." desktop_app.py
   ```
2. 빌드가 완료되면 프로젝트 폴더 안의 `dist\desktop_app\` 폴더에 **`desktop_app.exe`** 파일이 생성됩니다! 이제 이 파일을 더블클릭하면 윈도우용 데스크톱 앱이 실행됩니다.

---

### 🍎 2. 맥(Mac) 빌드 가이드

**1단계: 파이썬(Python) 설치**
1. 맥의 `터미널(Terminal)` 앱을 엽니다.
2. Homebrew가 없다면 먼저 설치합니다.
   ```bash
   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
   ```
3. Homebrew를 이용해 파이썬을 설치합니다.
   ```bash
   brew install python
   ```

**2단계: 가상환경 생성 및 패키지 설치**
1. 터미널에서 소스 코드가 있는 폴더로 이동합니다. (예: `cd ~/Desktop/자산관리`)
2. 가상환경을 생성하고 활성화합니다.
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
   *(좌측에 `(venv)`가 표시되면 성공입니다.)*
3. 필수 라이브러리를 설치합니다.
   ```bash
   pip install -r requirements.txt
   pip install pyinstaller
   ```

**3단계: 프로그램 빌드 (.app 만들기)**
1. 가상환경이 켜진 상태에서 아래 빌드 명령어를 그대로 복사해서 붙여넣습니다. (구분자가 `:` 인 것에 주의하세요)
   ```bash
   pyinstaller --noconfirm --onedir --windowed --console --add-data "templates:templates" --add-data "static:static" --add-data "client_secret.json:." desktop_app.py
   ```
2. 빌드가 완료되면 프로젝트 폴더 안의 `dist/` 폴더에 **`desktop_app.app`** 앱이 생성됩니다! 이제 런치패드나 독(Dock)에 올려두고 클릭하여 맥용 앱으로 사용할 수 있습니다.

---

## 🔐 보안 및 깃허브 관리 (Git Ignore)

이 프로젝트는 소스 코드를 깃허브(GitHub) 등에 공개하거나 백업할 때, **개인 정보와 민감한 키 파일이 유출되지 않도록** `.gitignore`가 설정되어 있습니다.

### 🚫 Git 커밋에서 자동 제외되는 파일들 (업로드 안 됨)
* `client_secret.json`: 구글 로그인 연동을 위한 클라우드 고유 키 파일 (가장 중요)
* `token.json`: 한 번 로그인하면 저장되는 사용자 인증 토큰 (컴퓨터 홈 디렉토리에 저장되어 깃 추적 불가)
* `venv/`: 수십 MB에 달하는 파이썬 가상환경 라이브러리 폴더
* `__pycache__/`, `.DS_Store` 등: 시스템 캐시 파일

### 🔄 새로운 컴퓨터에서 깃허브 코드를 받아 다시 개발/빌드하려면?
깃허브에 올라간 코드에는 민감한 파일과 무거운 라이브러리가 빠져 있습니다. 따라서 다른 컴퓨터에서 클론(`git clone`)을 받은 직후에는 **앱이 바로 실행되지 않습니다.** 

다시 정상적으로 실행하거나 빌드하려면 **다음 두 가지**를 반드시 직접 넣어주셔야 합니다.

1. **라이브러리 재설치**: 위 가이드의 '2단계'를 참고하여 가상환경(`venv`)을 만들고 `pip install -r requirements.txt`를 실행하세요.
2. **`client_secret.json` 넣기**: 구글 클라우드 콘솔에 접속하여 본인 프로젝트의 **[OAuth 클라이언트 ID JSON 파일]**을 다시 다운로드 받은 뒤, 이름을 `client_secret.json`으로 바꾸어 프로젝트 폴더 최상단에 직접 넣어주세요.
