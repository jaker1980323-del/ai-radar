"""Extract each upstream test independently. Refresh explicitly on a reviewed revision."""
import json
import re
import sys
from pathlib import Path
from urllib.request import urlopen

REV = "1fb798a7116e6d2941bd506aac3106e2945525fe"
BASE = "docs/docs/hardware-platforms/ascend-npus/model-deployment/best-practices/"
FILES = "qwen3_8b qwen3_5_35b_a3b glm_5_2 glm_5_3 kimi_k3 deepseek_r1 deepseek_v3_2 deepseek_v4_flash deepseek_v4_1_flash".split()


def extract(text, file):
    image = re.search(r"sglang:v([\d.]+)-cann([\d.]+)-a3", text)
    for part in re.finditer(r"^### [^\n]+\n(.*?)(?=^### |\Z)", text, re.M | re.S):
        fields = dict(re.findall(r"^\*\*([^*]+)\*\*:\s*([^\n]+)", part[1], re.M))
        if not fields.get("Model"):
            continue
        def argument(key):
            values = set(re.findall(r"--" + key + r"\s+(\d+)\b", part[1]))
            return int(values.pop()) if len(values) == 1 else None

        url = "https://github.com/sgl-project/sglang/blob/" + REV + "/" + BASE + file
        prefix, question = argument("gsp-system-prompt-len"), argument("gsp-question-len")
        yield dict(scenario=part[0].splitlines()[0][4:], prefix=prefix, model=fields["Model"], weight=fields.get("Model ID"),
                   precision=fields["Quantization"], hardware=fields["Hardware"],
                   cards=int(fields["Cards"]), mode=fields["Deploy Mode"],
                   dataset=fields["Dataset"], concurrency=argument("max-concurrency"),
                   input=prefix+question if prefix and question else argument("random-input-len"),
                   output=argument("gsp-output-len") or argument("random-output-len"),
                   ttft=fields.get("TTFT"), tpot=fields.get("TPOT"),
                   throughput=fields.get("Output Token Throughput"),
                   framework="SGLang", version=image[1] if image else None,
                   cann=image[2] if image else None, percentile=None,
                   testDate=None, accuracy=None, batch=None,
                   url=url+"#L"+str(text.count("\n", 0, part.start())+1))


if __name__ == "__main__":
    rows = []
    for name in FILES:
        file = name + ".mdx"
        if len(sys.argv) > 1:
            raw = (Path(sys.argv[1])/("new-"+file)).read_text(encoding="utf8")
        else:
            with urlopen("https://raw.githubusercontent.com/sgl-project/sglang/"+REV+"/"+BASE+file, timeout=20) as r:
                raw = r.read().decode()
        records = list(extract(raw, file))
        assert records and all(x["ttft"] or x["tpot"] or x["throughput"] for x in records)
        rows.extend(records)
    Path("catalog/performance.js").write_text(
        "window.RADAR_BENCH = "+json.dumps(rows, ensure_ascii=False, indent=2)+";\n", encoding="utf8")
    print(len(rows), "benchmark cases")
