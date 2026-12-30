"""Exact, versioned evidence checks. Never infer a chip spec from an entire page."""
import re
import subprocess
from tempfile import TemporaryDirectory
from pathlib import Path
import unicodedata
from urllib.parse import urlsplit
from scripts.cadence import digest

# Rules follow catalog/hardware.json source order. All patterns in a rule must match.
RULES = {
    "nvidia-h20": [
        [r"\bH20 SXM5 96 GB\b",r"\bH20 SXM5 141 GB\b"],
        [r"\bH20 Hopper GH100 9\.0 96 ?GB\b"]],
    "intel-gaudi3": [[r"Gaudi.{0,6}3 AI Accelerator HL-338 PCIe",r"128 ?GB (of )?HBM2e",
                      r"HBM Peak BW 3\.7 TB/s",r"TDP 600 ?W \(air cooling\)"]],
    "alibaba-zhenwu-810e": [
        [r"真武 ?810E [^。]{1,35}?96 ?GB 700 ?GB/s 已商业化开服"],
        [r"810E 与 M890 分别提供 700 GB/s",r"810E.{1,450}?96 GB",r"片间互联带宽 700 GB/s"]],
    # Column headers and the INT8 row are in the same four-SKU table.
    "qualcomm-x2-elite": [[r"X2E-88-100 X2E-84-100 X2E-80-100 X2E-78-100.{0,1500}?TOPS \(INT8\) 80 85 80 80\b",
                            r"Hexagon.{0,12}NPU"]],
    "intel-lunar-lake": [
        [r"Ultra 9 Processor 288V",r"NPU Peak TOPS \(Int8\) 48\b"],
        [r"Ultra 9 288V \([^)]{1,60}\) 48 TOPS NPU"],
        [r"288V.{0,120}?48\b",r"Integrated Intel.{0,4} AI Boost, up to 48 TOPS"]],
    "amd-ryzen-ai-300": [[r"AI 9 HX 370 .{0,130}?Yes \(50 TOPS\)"],
                         [r"Ryzen.{0,6}AI 9 HX 370",r"NPU.{0,75}?Up to 50 TOPS"]],
    "huawei-ascend-910b": [[r"硬件环境 910B、910C 软件版本 MindIE 2\.3\.0",r"MindIE Motor"]],
    "huawei-ascend-910c": [[r"Atlas 900 A3 SuperPoD.{1,65}384 Ascend 910C chips"]],
}


def document(url, fetch, strip):
    raw = fetch(url)
    if isinstance(raw, bytes):
        if not raw.startswith(b"%PDF-") or len(raw)>5_000_000:
            raise ValueError("Unexpected PDF")
        with TemporaryDirectory() as folder:
            Path(folder,"source.pdf").write_bytes(raw)
            subprocess.run(["pdftotext","-enc","UTF-8","-layout","-f","1","-l","12","source.pdf","source.txt"],
                           cwd=folder,capture_output=True,timeout=12,check=True)
            text=Path(folder,"source.txt").read_text(encoding="utf8")
    else:
        text=strip(raw)
        # Ascend renders its official article from a serialized Nuxt payload.
        if urlsplit(url).hostname=="www.hiascend.com" and "/developer/techArticles/" in url:
            text+=" "+raw
    text=" ".join(unicodedata.normalize("NFKC",text).split())
    if len(text)<200 or re.search("access denied|security verification|captcha challenge",text[:180],re.I):
        raise ValueError("Incomplete source")
    return text


def verify(key, sources, read):
    mismatch=None
    for index, patterns in enumerate(RULES[key]):
        if index>=len(sources):
            break
        url=sources[index]
        try:
            text=read(url)
        except (OSError,RuntimeError,ValueError,subprocess.SubprocessError):
            continue
        if all(re.search(p,text,re.I) for p in patterns):
            return dict(source=url,current=digest([key,patterns]),review=False)
        mismatch=dict(source=url,review=True)
    return mismatch
