"""Mia 5화 앱 장면 — Android 에뮬레이터 실제 녹화(take.mp4)에서 타자 구간을 사람 속도로 늘리고 찾는 중을 잘라 app.mp4 를 만든다.

    python3 build_app.py <작업폴더>      # 작업폴더/take.mp4 → take-30.mp4 → app.mp4

녹화(12/14, 에뮬레이터 WithGod_Phone_26 · 상태 막대 데모 모드 11:17): 홈 → 입력창 탭 → adb 로 한 글자씩
"First Christmas without my grandma and I miss her so much." 입력 → 보내기 → 실제 응답(고린도전서 13:13과 풀이,
다음 카드 고린도후서 6:10). 예약 실행이라 iOS 시뮬레이터를 탭할 수 없어 Android 에서 녹화했다(README 「앱 시연」).
에뮬레이터 DNS 가 안 잡혀 `-dns-server 8.8.8.8,1.1.1.1` 로 다시 띄웠다.

- adb 타자가 초당 약 11자로 너무 빨라 0.75배로 늘린다(초당 약 8자, 화면은 그대로 시간만).
- 녹화 7.3–9.75초에 Gboard 가 죽어(GrammarChecker 네이티브 크래시) 키보드 자리가 비었다 — 입력창 글자는 정상이라
  그 구간만 녹화 9.85초의 키보드 그림(y 1560 아래)을 덮어 이어 간다(글자는 실제 입력 그대로).
- 보내기 뒤 찾는 중(11.6–16.6초)은 잘라 낸다.

app.mp4 시각: 0–1.3 = 녹화 2.4–3.7 · 1.3–8.83 = 타자 3.7–9.35(0.75배) · 8.83–10.68 = 녹화 9.75–11.6(보내기) ·
10.68~ = 녹화 16.6~ (app = 녹화 − 5.92). 멈출 장면 = 녹화 32.6초(풀이가 끝까지 나오고 다음 카드 전) = app 26.74(프레임 802 — 마침표까지 찍히고 다음 카드 전).
"""
import subprocess
import sys
from pathlib import Path

w = Path(sys.argv[1])
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(w / 'take.mp4'), '-vf', 'fps=30', '-c:v', 'libx264', '-crf', '14',
                '-preset', 'fast', '-pix_fmt', 'yuv420p', str(w / 'take-30.mp4')], check=True)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '9.85', '-i', str(w / 'take-30.mp4'), '-frames:v', '1',
                '-vf', 'crop=1080:850:0:1560', str(w / 'kb.png')], check=True)
parts = [  # (시작, 끝, 배속)
    (2.4, 3.7, 1.0),
    (3.7, 9.35, 0.75),  # 9.35–9.75 는 입력창까지 사라지는 갱신 문제 — 잘라 냄
    (9.75, 11.6, 1.0),
    (16.6, 34.0, 1.0),
]
fl, labels = ["[0:v][1:v]overlay=0:1560:enable='between(t,7.28,9.8)'[pk]"], []
SPLIT = f"[pk]split={len(parts)}" + ''.join(f"[s{i}]" for i in range(len(parts)))
fl.append(SPLIT)
for i, (a, b, sp) in enumerate(parts):
    fl.append(f"[s{i}]trim=start={a}:end={b},setpts=(PTS-STARTPTS)/{sp},fps=30[v{i}]")
    labels.append(f"[v{i}]")
fl.append(''.join(labels) + f"concat=n={len(parts)}:v=1:a=0[out]")
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(w / 'take-30.mp4'), '-i', str(w / 'kb.png'), '-filter_complex', ';'.join(fl), '-map', '[out]',
                '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', str(w / 'app.mp4')], check=True)
print('app.mp4 ok')
