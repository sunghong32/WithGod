"""Mia 3화 앱 장면 — Android 에뮬레이터 실제 녹화(take-30.mp4)에서 타자 구간을 사람이 치는 속도로 줄여 app.mp4 를 만든다.

    python3 build_app.py <작업폴더>      # 작업폴더/take-30.mp4 → app.mp4

녹화(11/30, 에뮬레이터 WithGod_Phone_26 · 앱 1.6.1, 상태 막대 데모 모드 11:48): 홈 → 입력창 탭 → 화면 키보드가 올라온 채
"I feel like everyone my age is ahead of me." 입력 → 보내기 → 실제 응답(시편 71:5, 71:17, 73:28).
이번 회는 예약 실행이라 iOS 시뮬레이터를 탭할 수단이 없어(업데이트 안내 창을 닫을 수 없음) adb 로 탭·입력되는 Android 로 녹화했다.

- 녹화 8.1–9.8초에 키보드 그림이 통째로 비는 에뮬레이터 화면 갱신 문제가 있어 그 구간을 잘라 낸다.
- 타자(2.7–13.9초, 초당 약 4.5자)는 1.5배로 — 초당 약 6.8자(1화와 같은 생각, 화면은 그대로 시간만 줄인다).
- 보내기 뒤는 녹화 그대로.

app.mp4 시각: 0–1.2 = 녹화 1.5–2.7 · 1.2–7.53 = 타자(1.5배) · 7.53~ = 녹화 13.9~ (app = 녹화 − 6.37).
"""
import subprocess
import sys
from pathlib import Path

w = Path(sys.argv[1])
parts = [  # (시작, 끝, 배속)
    (1.5, 2.7, 1.0),
    (2.7, 8.1, 1.5),
    (9.8, 13.9, 1.5),
    (13.9, None, 1.0),
]
fl, labels = [], []
for i, (a, b, sp) in enumerate(parts):
    trim = f"trim=start={a}" + (f":end={b}" if b else '')
    fl.append(f"[0:v]{trim},setpts=(PTS-STARTPTS)/{sp},fps=30[v{i}]")
    labels.append(f"[v{i}]")
fl.append(''.join(labels) + f"concat=n={len(parts)}:v=1:a=0[out]")
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(w / 'take-30.mp4'), '-filter_complex', ';'.join(fl), '-map', '[out]',
                '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', str(w / 'app.mp4')], check=True)
print('app.mp4 ok')
