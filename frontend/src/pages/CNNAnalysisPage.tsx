import React, { useEffect, useState } from "react";
import { AlertCircle, AlertTriangle, Brain, CheckCircle2, Loader2 } from "lucide-react";
import api from "../api/client";
import { CNNPrediction, EvidenceFile } from "../types";
import { StatusBadge } from "../components/StatusBadge";

interface CNNModelStatus {
  is_trained: boolean;
  status: string;
  model_version: string;
}

export const CNNAnalysisPage: React.FC = () => {
  const [images, setImages] = useState<EvidenceFile[]>([]);
  const [selectedId, setSelectedId] = useState("");
  const [modelStatus, setModelStatus] = useState<CNNModelStatus | null>(null);
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState("");
  const [latestResult, setLatestResult] = useState<CNNPrediction | null>(null);
  const [history, setHistory] = useState<CNNPrediction[]>([]);

  const loadHistory = async () => {
    const res = await api.get("/forensics/cnn/history/");
    setHistory(res.data.results ?? res.data);
  };

  useEffect(() => {
    let active = true;
    const init = async () => {
      setLoading(true);
      setError("");
      try {
        const [statusRes, evRes, histRes] = await Promise.all([
          api.get("/forensics/cnn/status/"),
          api.get("/evidence/?file_category=IMAGE"),
          api.get("/forensics/cnn/history/"),
        ]);
        if (!active) return;
        setModelStatus(statusRes.data);
        const list: EvidenceFile[] = evRes.data.results ?? evRes.data;
        setImages(list);
        if (list.length > 0) setSelectedId(String(list[0].id));
        setHistory(histRes.data.results ?? histRes.data);
      } catch (err: any) {
        if (!active) return;
        setError(err?.response?.data?.detail || "Failed to load CNN analysis data from the server.");
      } finally {
        if (active) setLoading(false);
      }
    };
    init();
    return () => {
      active = false;
    };
  }, []);

  const canRunInference = Boolean(
    !loading && !running && selectedId && modelStatus?.is_trained
  );

  const runCNN = async () => {
    if (!canRunInference) return;
    setRunning(true);
    setError("");
    try {
      const res = await api.post("/forensics/cnn/", { evidence_id: Number(selectedId) });
      setLatestResult(res.data);
      await loadHistory();
    } catch (err: any) {
      setError(err?.response?.data?.detail || "CNN inference failed.");
    } finally {
      setRunning(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-white">CNN Deep Learning Tampering Analysis</h1>
          <p className="text-xs text-slate-400 mt-0.5">Convolutional Neural Network inference on image evidence</p>
        </div>
        {modelStatus && (
          <div className="flex items-center gap-2 text-xs">
            <StatusBadge status={modelStatus.status} />
            <span className="font-mono text-slate-400">{modelStatus.model_version}</span>
          </div>
        )}
      </div>

      {error && (
        <div className="p-4 rounded-xl bg-rose-500/10 border border-rose-500/30 flex items-start gap-3 text-xs text-rose-200">
          <AlertCircle className="h-5 w-5 text-rose-400 shrink-0 mt-0.5" />
          <div>
            <div className="font-bold text-rose-300">Error</div>
            <p className="mt-0.5">{error}</p>
          </div>
        </div>
      )}

      {modelStatus && !modelStatus.is_trained && (
        <div className="p-4 rounded-xl bg-amber-500/10 border border-amber-500/30 flex items-start gap-3 text-xs text-amber-200">
          <AlertTriangle className="h-5 w-5 text-amber-400 shrink-0 mt-0.5" />
          <div>
            <div className="font-bold text-amber-300">MODEL NOT TRAINED</div>
            <p className="mt-1">
              No trained CNN model weights were found on the server. The platform never fabricates AI predictions or confidence scores.
              Train the model with <code className="bg-black/40 px-1.5 py-0.5 rounded">python backend/ai_models/train_cnn.py --data-dir &lt;dataset&gt;</code>, or use ELA &amp; pHash independently.
            </p>
          </div>
        </div>
      )}

      <div className="bg-[#0D1322] border border-slate-800 rounded-xl p-5 flex flex-wrap gap-4 items-end text-xs">
        <div className="flex-1 min-w-[240px]">
          <label className="block text-slate-300 mb-1.5 font-medium">Image Evidence</label>
          <select
            value={selectedId}
            onChange={(e) => setSelectedId(e.target.value)}
            disabled={loading || images.length === 0}
            className="w-full bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2.5 text-white disabled:opacity-50"
          >
            {loading ? (
              <option value="">Loading image evidence...</option>
            ) : images.length === 0 ? (
              <option value="">No image evidence available — upload an image first</option>
            ) : (
              images.map((i) => (
                <option key={i.id} value={i.id}>
                  {i.evidence_id} ({i.case_id}) — {i.original_filename}
                </option>
              ))
            )}
          </select>
        </div>
        <button
          onClick={runCNN}
          disabled={!canRunInference}
          className="px-5 py-2.5 bg-blue-600 hover:bg-blue-500 disabled:opacity-50 disabled:cursor-not-allowed text-white font-semibold rounded-lg inline-flex items-center gap-2"
        >
          {running ? <Loader2 className="h-4 w-4 animate-spin" /> : <Brain className="h-4 w-4" />}
          {running ? "Running Inference..." : "Run CNN Inference"}
        </button>
      </div>

      {latestResult && (
        <div className="bg-[#0D1322] border border-slate-800 rounded-xl p-5 space-y-3 text-xs">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2 text-white font-semibold">
              <CheckCircle2 className="h-4 w-4 text-emerald-400" />
              <span>Latest Inference Result: {latestResult.evidence_code || `#${latestResult.evidence}`} — {latestResult.original_filename}</span>
            </div>
            <StatusBadge status={latestResult.prediction_label} />
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <div className="bg-[#070B14] border border-slate-800 rounded-lg p-3">
              <div className="text-slate-400">Prediction</div>
              <div className="text-white font-semibold mt-1">{latestResult.prediction_label}</div>
            </div>
            <div className="bg-[#070B14] border border-slate-800 rounded-lg p-3">
              <div className="text-slate-400">Confidence Score</div>
              <div className="text-white font-mono font-semibold mt-1">
                {latestResult.confidence_score !== null ? `${latestResult.confidence_score}%` : "N/A"}
              </div>
            </div>
            <div className="bg-[#070B14] border border-slate-800 rounded-lg p-3">
              <div className="text-slate-400">Model Version</div>
              <div className="text-cyan-300 font-mono mt-1">{latestResult.model_version}</div>
            </div>
          </div>
          <p className="text-[11px] text-slate-400">{latestResult.disclaimer}</p>
        </div>
      )}

      <div className="bg-[#0D1322] border border-slate-800 rounded-xl overflow-x-auto">
        <table className="w-full text-left text-xs">
          <thead className="bg-[#0A0F1C] text-slate-400 border-b border-slate-800">
            <tr>
              <th className="px-4 py-3">Evidence / Case</th>
              <th className="px-4 py-3">Model Status</th>
              <th className="px-4 py-3">Prediction</th>
              <th className="px-4 py-3">Confidence</th>
              <th className="px-4 py-3">Version</th>
              <th className="px-4 py-3">Timestamp</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/70">
            {loading ? (
              <tr>
                <td colSpan={6} className="px-4 py-8 text-center text-slate-400">
                  <span className="inline-flex items-center gap-2"><Loader2 className="h-4 w-4 animate-spin" /> Loading inference history...</span>
                </td>
              </tr>
            ) : history.length === 0 ? (
              <tr><td colSpan={6} className="px-4 py-8 text-center text-slate-500">No CNN inference records yet.</td></tr>
            ) : (
              history.map((c) => (
                <tr key={c.id}>
                  <td className="px-4 py-3">
                    <div className="font-mono text-white">{c.evidence_code || `#${c.evidence}`}</div>
                    <div className="text-[11px] text-slate-400">{c.case_id ? `${c.case_id} · ` : ""}{c.original_filename || ""}</div>
                  </td>
                  <td className="px-4 py-3"><StatusBadge status={c.model_status} /></td>
                  <td className="px-4 py-3"><StatusBadge status={c.prediction_label} /></td>
                  <td className="px-4 py-3 font-mono text-white">{c.confidence_score !== null ? `${c.confidence_score}%` : "N/A"}</td>
                  <td className="px-4 py-3 font-mono text-slate-400">{c.model_version}</td>
                  <td className="px-4 py-3 text-slate-400">{new Date(c.created_at).toLocaleString()}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};
