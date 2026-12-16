import React, { useEffect, useState } from "react";
import { Play } from "lucide-react";
import api from "../api/client";
import { EvidenceFile, ImageAnalysis } from "../types";
import { AuthEvidenceImage } from "../components/AuthEvidenceImage";
import { StatusBadge } from "../components/StatusBadge";

export const ImageAnalysisPage: React.FC = () => {
  const [images, setImages] = useState<EvidenceFile[]>([]);
  const [selectedId, setSelectedId] = useState("");
  const [quality, setQuality] = useState(90);
  const [running, setRunning] = useState(false);
  const [result, setResult] = useState<ImageAnalysis | null>(null);
  const [history, setHistory] = useState<ImageAnalysis[]>([]);

  const loadHistory = () => {
    api.get("/forensics/image-analysis/history/").then((res) => setHistory(res.data.results ?? res.data));
  };

  useEffect(() => {
    api.get("/evidence/?file_category=IMAGE").then((res) => {
      const list = res.data.results ?? res.data;
      setImages(list);
      if (list.length > 0) setSelectedId(String(list[0].id));
    });
    loadHistory();
  }, []);

  const runAnalysis = async () => {
    if (!selectedId) return;
    setRunning(true);
    try {
      const res = await api.post("/forensics/image-analysis/", { evidence_id: Number(selectedId), quality });
      setResult(res.data);
      loadHistory();
    } finally {
      setRunning(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-bold text-white">Image Forensic Analysis Suite</h1>
        <p className="text-xs text-slate-400 mt-0.5">Combined Error Level Analysis (ELA), Perceptual Hashing (pHash), and CNN Inference</p>
      </div>

      <div className="bg-[#0D1322] border border-slate-800 rounded-xl p-5 flex flex-wrap gap-4 items-end text-xs">
        <div className="flex-1 min-w-[240px]">
          <label className="block text-slate-300 mb-1.5 font-medium">Select Image Evidence</label>
          <select value={selectedId} onChange={(e) => setSelectedId(e.target.value)} className="w-full bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2.5 text-white">
            {images.length === 0 && <option value="">No image evidence uploaded</option>}
            {images.map((img) => (
              <option key={img.id} value={img.id}>{img.evidence_id} — {img.original_filename}</option>
            ))}
          </select>
        </div>
        <div className="w-36">
          <label className="block text-slate-300 mb-1.5 font-medium">ELA Quality ({quality}%)</label>
          <input type="range" min={50} max={98} value={quality} onChange={(e) => setQuality(Number(e.target.value))} className="w-full" />
        </div>
        <button
          onClick={runAnalysis}
          disabled={running || !selectedId}
          className="px-5 py-2.5 bg-blue-600 hover:bg-blue-500 disabled:opacity-50 text-white font-semibold rounded-lg inline-flex items-center gap-2"
        >
          <Play className="h-4 w-4" />
          {running ? "Analysing..." : "Run Full Image Analysis"}
        </button>
      </div>

      {result && (
        <div className="bg-[#0D1322] border border-slate-800 rounded-xl p-6 space-y-5">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h2 className="text-sm font-bold text-white">{result.evidence_code} — {result.original_filename}</h2>
            {result.cnn_prediction && <StatusBadge status={result.cnn_prediction.prediction_label} />}
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <div className="text-xs text-slate-400 mb-2">Original Decrypted Image</div>
              <AuthEvidenceImage evidenceId={result.evidence} alt="Original" className="w-full h-64 object-contain bg-[#070B14] rounded-lg border border-slate-800" />
            </div>
            <div>
              <div className="text-xs text-slate-400 mb-2">ELA Output (Q={result.ela_result?.quality_level})</div>
              {result.ela_result?.ela_image_url && (
                <img src={result.ela_result.ela_image_url} alt="ELA" className="w-full h-64 object-contain bg-[#070B14] rounded-lg border border-slate-800" />
              )}
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
            <div className="bg-[#070B14] border border-slate-800 p-4 rounded-lg space-y-1">
              <div className="text-slate-400 font-semibold">ELA Metrics</div>
              <div className="text-white">Mean Error: {result.ela_result?.mean_error}</div>
              <div className="text-white">Max Error: {result.ela_result?.max_error}</div>
              <div className="text-slate-400 mt-1">{result.ela_result?.observations}</div>
            </div>
            <div className="bg-[#070B14] border border-slate-800 p-4 rounded-lg space-y-1">
              <div className="text-slate-400 font-semibold">Perceptual Hash (pHash)</div>
              <div className="font-mono text-cyan-300 break-all">{result.phash_result?.phash_value}</div>
              <div className="text-slate-400 mt-1">{result.phash_result?.observations}</div>
            </div>
            <div className="bg-[#070B14] border border-slate-800 p-4 rounded-lg space-y-1">
              <div className="text-slate-400 font-semibold">CNN Inference</div>
              <div className="text-white">Status: {result.cnn_prediction?.model_status}</div>
              <div className="text-white">
                Confidence: {result.cnn_prediction?.confidence_score !== null && result.cnn_prediction?.confidence_score !== undefined ? `${result.cnn_prediction.confidence_score}%` : "N/A"}
              </div>
              <div className="text-[11px] text-slate-400 mt-1">{result.cnn_prediction?.disclaimer}</div>
            </div>
          </div>
        </div>
      )}

      <div className="bg-[#0D1322] border border-slate-800 rounded-xl p-5">
        <h3 className="text-sm font-semibold text-white mb-3">Recent Image Analysis History</h3>
        <div className="space-y-2 text-xs">
          {history.length === 0 ? (
            <p className="text-slate-500">No image analyses recorded yet.</p>
          ) : (
            history.map((h) => (
              <div key={h.id} onClick={() => setResult(h)} className="cursor-pointer p-3 rounded-lg bg-[#070B14] border border-slate-800 hover:border-blue-500/40 flex justify-between items-center">
                <div>
                  <span className="font-mono text-cyan-400">{h.evidence_code}</span> — <span className="text-white">{h.original_filename}</span>
                  <div className="text-slate-400 mt-0.5">{h.summary}</div>
                </div>
                <span className="text-slate-500">{new Date(h.created_at).toLocaleString()}</span>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
};
