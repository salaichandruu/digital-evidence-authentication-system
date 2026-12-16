# CNN Forensic Image Dataset Instructions

To enable live CNN-based tampering inference, train the model using a documented, properly labelled forensic image dataset.

## Recommended Datasets
1. **CASIA v2.0** (Institute of Automation, Chinese Academy of Sciences) — contains authentic (`Au`) and spliced/copy-move tampered (`Tp`) images.
2. **Columbia Uncompressed Image Splicing Detection Evaluation Dataset**.

## Expected Directory Structure
```text
dataset/
├── authentic/
│   ├── img_001.jpg
│   └── ...
└── tampered/
    ├── tp_001.jpg
    └── ...
```

## Training & Evaluation Command
From the `backend/` directory:
```powershell
python ai_models/train_cnn.py --data-dir C:\path\to\dataset --epochs 20 --batch-size 32
```

This generates:
- `backend/ai_models/weights/tampering_cnn.keras`
- `backend/ai_models/weights/model_metadata.json`

When weights are not present, the platform explicitly reports `MODEL_NOT_TRAINED` and provides ELA and pHash results independently without fabricating AI predictions.
