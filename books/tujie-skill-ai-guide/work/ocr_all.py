#!/usr/bin/env python3
"""OCR 全书: 等渲染完成 → 逐页 Tesseract chi_sim → text/pXXX.txt"""
import subprocess, os, time, glob

PAGES = '/workspace/books/tujie-skill-ai-guide/work/pages'
OUT = '/workspace/books/tujie-skill-ai-guide/work/text'
os.makedirs(OUT, exist_ok=True)
TOTAL = 202

# 等待渲染完成（最多 15 分钟）
t0 = time.time()
while len(glob.glob(f'{PAGES}/p*.png')) < TOTAL:
    if time.time() - t0 > 900:
        print('等待渲染超时，OCR 已就绪页'); break
    time.sleep(15)

done_cnt = skip = fail = 0
for i in range(1, TOTAL + 1):
    src = f'{PAGES}/p{i:03d}.png'
    dst = f'{OUT}/p{i:03d}.txt'
    if not os.path.exists(src):
        fail += 1; continue
    if os.path.exists(dst):
        skip += 1; continue
    try:
        subprocess.run(['tesseract', src, dst[:-4], '-l', 'chi_sim'],
                       capture_output=True, timeout=120)
        done_cnt += 1
        if i % 20 == 0:
            print(f'OCR 进度 {i}/{TOTAL}', flush=True)
    except Exception as e:
        print(f'p{i:03d} 失败: {e}', flush=True)
        fail += 1

print(f'OCR 完成: 新增 {done_cnt}, 跳过 {skip}, 失败 {fail}')
