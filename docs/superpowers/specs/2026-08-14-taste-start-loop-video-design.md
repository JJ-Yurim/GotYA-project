# 취향 테스트 시작 화면 통합 루프 영상 설계

## 목표

취향 테스트 시작 화면에서 배경 캡슐과 중앙 캡슐 기계를 하나의 영상으로 재생한다. 서로 다른 레이어의 움직임이 따로 노는 문제를 없애고, 사용자가 화면에 머무는 동안 자연스럽게 반복되는 장면을 만든다.

## 화면 구성

- 기존의 밝은 흰색·연분홍 파스텔 배경과 캡슐 배치를 유지한다.
- 중앙에는 기존 민트색 캡슐 기계를 같은 크기와 정면 구도로 배치한다.
- `GotYA World` 제목과 `Start!` 버튼은 영상에 포함하지 않는다. 웹 화면에서 선명하게 표시한다.
- 영상에는 문구, 로고, 워터마크, 추가 소품을 넣지 않는다.

## 움직임

- 영상 길이는 5~6초이며 처음과 끝이 눈에 띄지 않게 연결되는 무한 루프다.
- 좌우 배경 캡슐은 각기 다른 작은 높이와 타이밍으로 부드럽고 통통 튄다.
- 중앙 기계 본체와 카메라는 고정한다.
- 분홍색 손잡이는 축을 벗어나지 않고 천천히 한 바퀴 회전한다.
- 유리 구 안의 공들은 형태를 유지하며 가볍게 흔들리고 서로 조금씩 위치를 바꾼다.
- 배출구에서는 캡슐이 나오지 않는다.

## 금지 조건

- 카메라 이동, 줌, 화면 흔들림, 장면 전환 금지
- 기계·손잡이·캡슐의 형태 변형, 복제, 소멸 금지
- 새 캡슐 생성 및 배출 금지
- 손잡이가 기계에서 떨어지거나 크기가 변하는 동작 금지
- 과도한 속도, 강한 충돌, 정신없는 움직임 금지
- 색상·조명·화면 비율 변화 금지

## 힉스필드용 프롬프트

### 메인 프롬프트

Use the uploaded image as the exact visual reference and preserve the original composition, colors, lighting, capsule machine design, and camera framing. Create a seamless 6-second looping animation. Keep the central mint-colored capsule machine completely fixed in position and shape. Slowly rotate only the pink crank handle around its exact center axis for one gentle full turn during the loop. Inside the glass globe, let the colorful capsule balls softly jiggle and shift slightly while preserving their exact shapes and colors. Animate the pastel capsule balls in the left and right background with small, playful, soft bouncing motions at varied timing, as if they are lightly bouncing on the floor. Keep the overall motion calm, cute, lively, and cohesive. The first and final frames must match naturally for a perfect infinite loop. No capsule should come out of the dispenser. No camera movement, no zoom, no scene transition, no text, no logo, and no new objects.

### 네거티브 프롬프트

Do not redesign, deform, melt, duplicate, replace, resize, or move the capsule machine. Do not detach or distort the crank handle. Do not change the camera angle, framing, background layout, lighting, or pastel color palette. Do not eject any capsule. Do not add text, logos, people, hands, particles, or extra objects. Avoid fast motion, strong shaking, chaotic bouncing, flickering, morphing, warping, blur, cuts, and sudden changes. Keep the machine sharp and stable throughout the entire loop.

## 권장 생성 설정

- 입력 방식: 이미지 기반 영상 생성
- 길이: 6초
- 화면 비율: 현재 시작 화면 배경 이미지와 동일한 16:9
- 움직임 강도: 낮음 또는 중간 이하
- 카메라 모션: 없음
- 루프 기능이 있으면 활성화
- 해상도: 최소 1920×1080
- 프레임률: 24fps 또는 30fps
- 내보내기: MP4, H.264, 음소거

## 웹 적용 범위

- 완성 영상을 기존 시작 화면 배경 영상과 중앙 기계 이미지 대신 하나의 전체 화면 영상으로 사용한다.
- 제목과 Start 버튼은 현재 HTML 요소로 유지한다.
- Start 클릭 시 추가 기계 애니메이션 없이 질문 화면으로 이동한다.
- 영상 로딩 전에는 같은 구도의 정적 이미지를 포스터로 표시한다.
- 모션 감소 설정에서는 정적 포스터를 사용한다.

## 검수 기준

- 반복 경계에서 화면이 튀거나 끊기지 않는다.
- 기계의 위치, 크기, 외형이 영상 내내 변하지 않는다.
- 손잡이가 정확한 중심축을 기준으로 회전한다.
- 내부 공과 배경 캡슐의 움직임이 과하지 않다.
- 배출구에서 캡슐이 나오지 않는다.
- 영상 위에 표시되는 제목과 버튼의 가독성을 해치지 않는다.
