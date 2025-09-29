# 衛生福利部臺東醫院醫事檢驗科

本專案提供腎絲球過濾率（eGFR）計算工具，協助臨床人員與資訊系統在臺東醫院
醫事檢驗科的使用情境下快速取得 CKD-EPI 2021、CKD-EPI 2009 與 MDRD 2006 三種
常見公式的估算結果。除了可程式化呼叫外，也提供簡易的命令列介面以進行單次或
三種公式同時計算的試算作業。

## Installation

The project has no external dependencies beyond Python itself.  Clone the
repository and install the package in editable mode if desired:

```bash
pip install -e .
```

## Command-line usage

```bash
python -m egfr --creatinine 1.0 --age 60 --sex female --equation ckd-epi-2021
```

若想要同時計算所有可用公式，可將 `--equation` 設為 `all`：

```bash
python -m egfr --creatinine 1.2 --age 50 --sex male --equation all
```

### Arguments

| Flag | Description |
| ---- | ----------- |
| `--creatinine` | Serum creatinine in mg/dL. |
| `--age` | Age in years. |
| `--sex` | Biological sex (`male` or `female`). |
| `--equation` | One of `ckd-epi-2021`, `ckd-epi-2009`, `mdrd-2006`, or `all`. |
| `--black` | Include the race coefficient (where applicable). |

## Programmatic usage

```python
from egfr import calculate_all_egfr, calculate_egfr

egfr_value = calculate_egfr(1.0, 60, "female", equation="ckd-epi-2021")
print(f"Estimated GFR: {egfr_value:.2f} mL/min/1.73 m^2")

all_values = calculate_all_egfr(1.0, 60, "female")
for equation, value in all_values.items():
    print(f"{equation}: {value:.2f} mL/min/1.73 m^2")
```

## Tests

```bash
pytest
```