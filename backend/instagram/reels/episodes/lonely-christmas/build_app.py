"""Mia 6화 앱 장면 — Android 에뮬레이터 실제 녹화(take.mp4)에서 키보드가 빈 구간을 메우고 찾는 중을 잘라 app.mp4 를 만든다.

    python3 build_app.py <작업폴더>      # 작업폴더/take.mp4 → take-30.mp4 → app.mp4

녹화(12/23, 에뮬레이터 WithGod_Phone_26 · 상태 막대 데모 모드 10:14 P.M.): 업데이트 안내 「Later」 → 홈 → 입력창 탭 → adb 로 한 글자씩
"Christmas Eve alone. Everyone has someone but me." 입력 → 보내기 → 실제 응답(요한복음 16:32와 풀이, 다음 카드 데살로니가전서 4:17).
예약 실행(`claude -p`)이라 iOS 시뮬레이터를 탭할 수 없어 Android 에서 녹화했다(README 「앱 시연」). 에뮬레이터는 `-dns-server 8.8.8.8,1.1.1.1`.

- 타자는 초당 약 7.5자라 늘리지 않는다.
- 녹화 6.27–8.45초에 Gboard 가 비어 키보드 자리가 하얗다 — 입력창 글자는 정상이라 그 구간만 녹화 9.0초의 키보드 그림(y 1560 아래)을 덮는다.
- 보내기 뒤 찾는 중(11.6–16.3초)은 잘라 낸다. 구절은 16.55초부터 흘러나온다.
- 풀이가 「…toward someone who can sit with you.」까지 나오고 다음 카드가 시작되기 전 = 녹화 38.13초(38.2초에 다음 카드).

app.mp4 시각: 0–9.6 = 녹화 2.0–11.6 · 9.6~ = 녹화 16.3~ (app = 녹화 − 6.7). 구절 시작 app 9.85 · 멈출 장면 app 31.43.
"""
import subprocess
import sys
from pathlib import Path

w = Path(sys.argv[1])
if not (w / 'take-30.mp4').exists():
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(w / 'take.mp4'), '-vf', 'fps=30', '-c:v', 'libx264', '-crf', '14',
                    '-preset', 'fast', '-pix_fmt', 'yuv420p', str(w / 'take-30.mp4')], check=True)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '9.0', '-i', str(w / 'take-30.mp4'), '-frames:v', '1',
                '-vf', 'crop=1080:850:0:1560', str(w / 'kb.png')], check=True)
parts = [(2.0, 11.6), (16.3, 38.2)]
fl = ["[0:v][1:v]overlay=0:1560:enable='between(t,6.24,8.48)'[pk]", "[pk]split=2[s0][s1]"]
for i, (a, b) in enumerate(parts):
    fl.append(f"[s{i}]trim=start={a}:end={b},setpts=PTS-STARTPTS,fps=30[v{i}]")
fl.append("[v0][v1]concat=n=2:v=1:a=0[out]")
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(w / 'take-30.mp4'), '-i', str(w / 'kb.png'), '-filter_complex', ';'.join(fl),
                '-map', '[out]', '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', str(w / 'app.mp4')], check=True)
print('app.mp4 ok')
