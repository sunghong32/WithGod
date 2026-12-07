"""Mia 4화 앱 장면 — Android 에뮬레이터 실제 녹화(take.mp4)에서 타자 구간을 줄여 app.mp4 를 만든다.

    python3 build_app.py <작업폴더>      # 작업폴더/take.mp4 → take-30.mp4 → app.mp4

녹화(12/7, 에뮬레이터 WithGod_Phone_26 · 상태 막대 데모 모드 9:52): 홈 → 입력창 탭 → 화면 키보드로
"Money is so tight and I keep doing the math at night." 입력 → 보내기 → 실제 응답(이사야 33:6과 풀이).
예약 실행이라 iOS 시뮬레이터를 탭할 수 없어 adb 로 Android 에서 녹화했다(README 「앱 시연」).

- 녹화 9.7–15.2초에 키보드 그림이 통째로 비는 에뮬레이터 화면 갱신 문제가 있어 잘라 낸다(입력창 글자는 그만큼 건너뜀).
- 타자는 1.5배(화면은 그대로 시간만 줄인다). 보내기 뒤 찾는 중(23.4–24.8초)은 잘라 낸다.

app.mp4 시각: 0–5.47 = 녹화 1.5–9.7(1.5배) · 5.47–9.53 = 녹화 15.2–21.3(1.5배) · 9.53–11.63 = 녹화 21.3–23.4 ·
11.63~ = 녹화 24.8~ (app = 녹화 − 13.17). 멈출 장면 = 녹화 60.8초(풀이가 끝까지 나오고 다음 카드 전) = app 47.63.
"""
import subprocess
import sys
from pathlib import Path

w = Path(sys.argv[1])
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(w / 'take.mp4'), '-vf', 'fps=30', '-c:v', 'libx264', '-crf', '14',
                '-preset', 'fast', '-pix_fmt', 'yuv420p', str(w / 'take-30.mp4')], check=True)
parts = [  # (시작, 끝, 배속)
    (1.5, 9.7, 1.5),
    (15.2, 21.3, 1.5),
    (21.3, 23.4, 1.0),
    (24.8, 66.0, 1.0),
]
fl, labels = [], []
for i, (a, b, sp) in enumerate(parts):
    fl.append(f"[0:v]trim=start={a}:end={b},setpts=(PTS-STARTPTS)/{sp},fps=30[v{i}]")
    labels.append(f"[v{i}]")
fl.append(''.join(labels) + f"concat=n={len(parts)}:v=1:a=0[out]")
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(w / 'take-30.mp4'), '-filter_complex', ';'.join(fl), '-map', '[out]',
                '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', str(w / 'app.mp4')], check=True)
print('app.mp4 ok')
