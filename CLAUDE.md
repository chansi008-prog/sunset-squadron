# 노을 편대 (3D 공중전 + 공중 레이싱 웹게임)

사용자와의 대화, 화면 문구, 설명은 모두 한국어로 한다. 사용자는 개발자가 아니므로 쉬운 말로 설명한다.

## 개요
- `index.html` 한 파일로 된 정적 웹게임. 빌드 과정 없음. Three.js 0.160.0을 jsdelivr CDN에서 import map으로 불러온다.
- 주 사용 기기는 아이폰(사파리, 홈 화면 추가). GitHub Pages로 배포한다: https://chansi008-prog.github.io/sunset-squadron/ (main 브랜치에 올리면 자동 반영). 기울기 센서는 https에서만 동작한다.
- 그림, 3D 모델, 음악, 효과음은 모두 코드로 생성한다. 앱 아이콘(`icon.svg`에서 뽑은 PNG 4장)과 `manifest.webmanifest` 말고는 외부 에셋 파일이 없다.
- 비용이 드는 서비스는 쓰지 않는다.

## 코드 구역 (index.html 안의 `/* ───── 제목 ───── */` 주석으로 찾는다)
- 렌더러 / 3D 노이즈 / 셰이더 공통 / 화면 패스: 장면 → 저해상도 볼륨 구름 → 합성 → 입자 → 빛 번짐·햇살 → 색보정 → FXAA
- 기체 모델링: `buildPlayer(번호)`가 KF-21 형태 기체, `drone()` 무인기, `bomber()` 폭격기
- 지형: 16km 타일이 반복된다. 높이는 `hAt(x,z)`로 얻는다. 화면(GPU)과 충돌(JS)이 같은 `HF` 배열을 쓰므로 한쪽만 바꾸면 안 된다. 아치는 `arches`
- 지도: `MAP`(저장 키 `jet-map`) 0 노을 바위산, 1 푸른 산악. `KR`이 참이면 산악. 땅·하늘 색이 시작할 때 한 번 정해지므로 지도를 바꾸면 페이지를 새로 연다. 산악의 땅은 `koreaLand`, 다리는 `bridges`(충돌 `bridgeHit`), 색은 `KLAND`·`KWATER`. 산악 코스는 같은 `makeCourse`에서 `KR`일 때만 다르게 다듬는다
- 효과: `puff`(입자), `boom`(폭발), `Ribbon`(비행운)
- 게임 상태 / 갱신: `G`가 플레이어 상태, `en` 적과 과녁, `bul` 총알, `mis` 미사일, `wm` 아군 3기
- 공중 레이싱: `CDEF` 코스, `DIFF` 난이도별 상대 속도, `makeCourse`, `raceTick`, `targets`. `race`가 null이 아니면 레이스 중
- 음악: `SONG`(악보), `synth`(악기), `playStep`(편곡). menu / fight / race 세 곡
- 기울기(자이로) 조종: `gy`. 아이폰은 버튼을 누른 그 순간에만 권한을 물을 수 있다
- 메인 루프: `step(dt)`가 게임 진행, `frameRender`가 그리기

## 지킬 것
- 저장 키(localStorage)를 바꾸면 기록이 사라진다: `jet-best`, `jet-race-코스-난이도`(시간), 끝에 `-s`(점수), `jet-mode`, `jet-course`, `jet-diff`, `jet-gyro`, `jet-gs`, `jet-inv`, `jet-mus`, `jet-snd`, `jet-map`. 산악 기록은 `jet-best-m1`, `jet-race-m1-코스-난이도`
- 느리면 `Q` 배열의 화질 단계를 자동으로 낮춘다. 효과를 추가할 때는 아이폰 성능을 우선한다.
- `window.claude` 관련 코드는 Claude 아티팩트에서 센서 권한을 얻는 부분이다. 일반 웹에서는 건너뛴다.
- `window.__jet`은 테스트용 통로다. `tests/smoke.py`가 사용한다.
- 수정 후에는 `python3 tests/smoke.py`를 실행한다. 뒤에 0이나 1을 붙이면 그 지도만 돈다.

## 아직 확인하지 못한 것
- 실제 아이폰에서의 프레임, 발열, 첫 로딩 시간
- 실제 기울기 센서의 방향과 감도
- 음악과 효과음을 사람이 들었을 때의 균형
- 사람 기준 난이도 (지금은 자동 조종 봇 기준으로 맞춤)

## 다음 작업 후보
1. 아이폰 실기 테스트 결과 반영
2. 파일이 커졌으므로 `js/` 모듈로 분리 (동작을 바꾸지 않고 한 구역씩)
3. 도심 지도(빌딩 충돌과 적·아군의 빌딩 회피가 필요), 온라인 대전 등 새 기능
