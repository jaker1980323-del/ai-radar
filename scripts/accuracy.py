"""Rebuild from reviewed official tutorials at one pinned revision. No network."""
import json
import sys
from pathlib import Path

REV = "c2a3e11113a7e94f441cfa1073531686ee519f37"
ROOT = "https://github.com/vllm-project/vllm-ascend/blob/" + REV + "/docs/source/tutorials/models/"
TABLES = [
    ("DeepSeek-V4.1-Flash", "DeepSeek-V4.1-Flash-1214", 4058, 2),
    ("Qwen4-35B-A3B", "Qwen4-35B-A3B", 1591, 3),
    ("GLM5.3-Flash", "GLM-5.3-Flash", 2377, 3),
    ("Kimi-K3.1-Pro", "Kimi-K3.1-Pro", 3201, 6),
    ("HY4.1-Flash", "HY4.1-Flash", 644, 3),
]


def extract(folder):
    records = []
    for doc, model, start, size in TABLES:
        lines = (folder / (doc + ".md")).read_text(encoding="utf8").splitlines()
        if "Score" not in lines[start-3]:
            raise ValueError(doc)
        for number in range(start, start+size):
            cells = [x.strip().strip(chr(96)) for x in lines[number-1].strip("|").split("|")]
            params = "未知"
            precision = mode = "未知"
            batch = None
            if doc.startswith("Qwen"):
                hardware, dataset, metric, score = cells
                if metric != "Accuracy":
                    raise ValueError(metric)
            elif doc.startswith("Kimi"):
                dataset, _, metric, generation, score, hardware = cells
                if metric != "accuracy" or generation != "gen" or "PD separation" not in hardware:
                    raise ValueError(doc)
                mode = "PD 分离 · gen"
            elif doc.startswith("HY"):
                dataset, hardware, score, length, seq, output, bs, gen = cells
                batch = int(bs)
                params = f"{gen} · max-model-len {length} · max-num-seqs {seq} · max_out_len {output}"
                if dataset == "DeepSWE-mini":
                    params += "（单次调用上限，batch 指并行智能体试验数）"
            else:
                dataset, hardware, score, params = cells
                if doc.startswith("DeepSeek"):
                    precision = "W4A8" if "A3" in hardware else "MXFP"
                else:
                    mode = "PD 分离" + (" · 旧版 P DP2/TP8、D DP8/TP2" if "A3" in hardware else "")
            chip, = [h for h in ("A2", "A3", "950DT") if h in hardware]
            if not 0 <= float(score) <= 100:
                raise ValueError(score)
            records.append(dict(model=model, hardware=chip, dataset=dataset, accuracy=score,
                                unit="%" if "(%)" in lines[start-3] else "", batch=batch,
                                precision=precision, mode=mode, params=params, url=ROOT+doc+".md#L"+str(number)))
    return records


if __name__ == "__main__":
    rows = extract(Path(sys.argv[1]))
    Path("catalog/accuracy.js").write_text("window.RADAR_ACCURACY="+json.dumps(rows, ensure_ascii=False, indent=1)+";\n", encoding="utf8")
