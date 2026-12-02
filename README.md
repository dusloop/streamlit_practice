# 걸음의 에너지

팀 우로보로스의 에너지 하베스팅 신발 소감문을 바탕으로 만든 한국어 Streamlit 앱입니다.

탐구 과정, 가정 기반 발전량 계산, 사용자가 평가하는 신발 설계 비교, 충격량 모델, 웨어러블 보안과 해시 체험, 성찰 체크리스트를 제공합니다. 측정 데이터가 없는 부분은 시뮬레이션 가정으로 명시합니다. 원본 문서와 학번은 포함하지 않습니다.

## 실행

Python 3.12에서 다음 명령으로 실행합니다.

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Windows PowerShell에서는 가상환경을 `.venv\\Scripts\\Activate.ps1`로 활성화합니다.

## 웹 배포

**Streamlit Community Cloud:** 이 저장소를 연결하고 브랜치 `main`, 진입점 `app.py`, Python 3.12를 선택합니다.

**GitHub Pages:** Settings → Pages에서 Deploy from a branch, `main`, `/ (root)`를 선택합니다. `python scripts/build_web.py`는 루트와 `dist/`에 동일한 웹 실행본을 생성합니다. 앱 소스 수정 후 이 명령을 실행하고 생성 파일도 함께 커밋하면 자동 배포됩니다. Pages에서는 [Stlite](https://github.com/whitphx/stlite)가 같은 Streamlit 코드를 브라우저에서 실행합니다. 최초 방문에는 Python 런타임과 패키지 다운로드 시간이 필요합니다. 포함된 수동 Actions 워크플로는 추후 Source를 GitHub Actions로 전환했을 때 사용할 수 있습니다.

**Sites:** `.openai/hosting.json`은 별도로 만든 Sites 배포의 식별자입니다. GitHub 저장소의 생성이나 배포 완료를 의미하지 않습니다.

## 검사

```sh
python -m unittest discover -s tests -v
python scripts/build_web.py
```

테스트는 계산의 단위, 경계값, 에너지·평균 전력의 관계와 Streamlit 화면 전환을 검사합니다. Stlite의 실제 브라우저 실행과는 별도입니다.

## 해석 범위

- 에너지 모델은 `걸음 수 × 걸음당 입력 에너지 × 전체 효율`입니다. 가정값은 실측 결과가 아닙니다.
- 평균 전력은 전기에너지를 보행 시간으로 나눈 값입니다. 보행 속도에 따라 효율이 바뀌는 현상은 포함하지 않습니다.
- 충격량 계산은 동일한 질량계의 1차원 운동이며, 평균 알짜힘은 접촉력 자체가 아닙니다.
- 설계 점수는 사용자의 판단으로 실측 성능이 아닙니다.
- 해시는 암호화가 아니며 단독으로 데이터의 진위를 보장하지 않습니다.
- 원문의 백팩 관련 문헌 수치를 신발의 측정 결과로 옮기지 않았습니다.
- 입력은 세션 상태로 관리하며 별도의 데이터베이스나 외부 전송 코드를 두지 않습니다. 다운로드는 사용자가 선택합니다.

## 파일

`app.py`: 화면과 상호작용, `models.py`: 계산, `content.py`: 소감문 기반 요약, `tests/`: 검사, `scripts/build_web.py`: 웹 배포본 생성.
