# -*- coding: utf-8 -*-
"""渲染对比管线：PDF(交错序 源,刻,源,刻…) → 逐页 源基线vs刻页 差异指标 + 并排图
用法: python 渲染对比管线.py <源标签> <PDF路径> <基线glob前缀> <输出目录>
纪律: 幅度阈值30滤抗锯齿噪声；指标仅结构保真度量（Kimi 口径，不作美感分）
"""
import sys, glob, subprocess, json
from pathlib import Path
from PIL import Image, ImageChops

def main(tag, pdf, base_prefix, outdir):
    out = Path(outdir); out.mkdir(parents=True, exist_ok=True)
    tmp = out / "_png"; tmp.mkdir(exist_ok=True)
    for f in tmp.glob("*.png"): f.unlink()
    subprocess.run(["pdftoppm", "-r", "96", "-png", pdf, str(tmp / "pg")], check=True)
    pages = sorted(tmp.glob("pg-*.png"), key=lambda p: int(p.stem.split("-")[1]))
    n = len(pages) // 2
    metrics = {}
    for pno in range(1, n + 1):
        base_f = f"{base_prefix}{pno:02d}-{pno:02d}.png"
        if not Path(base_f).exists():
            alt = f"{base_prefix}{pno}-{pno}.png"
            base_f = alt if Path(alt).exists() else None
        rep_f = pages[2 * pno - 1]  # 交错序：位2p-1=源, 位2p=刻
        src_f = pages[2 * pno - 2]
        if base_f:  # 基线 vs 刻页（复刻保真度）；基线与PDF源页可能有跨文件噪声，以PDF内源页为辅证
            a = Image.open(base_f).convert("L").resize((1280, 720))
            b = Image.open(rep_f).convert("L").resize((1280, 720))
            diff = ImageChops.difference(a, b)
            hist = diff.histogram()
            hot = sum(hist[30:])  # >30 灰度差
            metrics[str(pno)] = round(hot / (1280 * 720) * 100, 2)
            side = Image.new("RGB", (1280, 1456), "white")
            side.paste(Image.open(base_f).convert("RGB").resize((1280, 720)), (0, 0))
            side.paste(Image.open(rep_f).convert("RGB").resize((1280, 720)), (0, 736))
            side.save(out / f"p{pno:02d}_并排.png")
    json.dump(metrics, open(out / "指标.json", "w"), ensure_ascii=False, indent=1)
    bad = {k: v for k, v in metrics.items() if v > 8}
    print(f"{tag}: {n}页指标 → {outdir}/指标.json")
    print(f"  >8% 待修页: {bad or '无'}")
    top = sorted(metrics.items(), key=lambda x: -x[1])[:8]
    print("  Top8:", top)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])
