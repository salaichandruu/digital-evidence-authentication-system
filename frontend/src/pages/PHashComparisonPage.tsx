import React, { useEffect, useState } from "react";
import { Hash } from "lucide-react";
import api from "../api/client";
import { EvidenceFile, PHashResult } from "../types";

export const PHashComparisonPage: React.FC = () => {
  const [images, setImages] = useState<EvidenceFile[]>([]);
  const [idA, setIdA] = useState("");
  const [idB, setIdB] = useState("");
  const [running, setRunning] = useState(false);
  const [result, setResult] = useState<PHashResult | null>(null);
  const [history, setHistory] = useState<PHashResult[]>([]);

  const loadHistory = () => {
    api.get("/forensics/phash/history/").then((res) => setHistory(res.data.results ?? res.data));
  };

  useEffect(() => {
    api.get("/evidence/?file_category=IMAGE").then((res) => {
      const list = res.data.results ?? res.data;
      setImages(list);
      if (list.length > 0) setIdA(String(list[0].id));
      if (list.length > 1) setIdB(String(list[1].id));
    });
    loadHistory();
  }, []);

  const runPHash = async () => {
    if (!idA) return;
    setRunning(true);
    try {
      const res = await api.post("/forensics/phash/", {
        evidence_id: Number(idA),
        ...(idB ? { compared_evidence_id: Number(idB) } : {}),
      });
      setResult(res.data);
      loadHistory();
    } finally {
      setRunning(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-bold text-white">Perceptual Hashing (pHash) Comparison</h1>
        <p className="text-xs text-slate-400 mt-0.5">Compute 64-bit perceptual hashes and measure visual similarity across images</p>
      </div>

      <div className="bg-[#0D1322] border border-slate-800 rounded-xl p-5 grid grid-cols-1 md:grid-cols-3 gap-4 items-end text-xs">
        <div>
          <label className="block text-slate-300 mb-1.5 font-medium">Primary Image</label>
          <select value={idA} onChange={(e) => setIdA(e.target.value)} className="w-full bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2.5 text-white">
            {images.map((i) => <option key={i.id} value={i.id}>{i.evidence_id} — {i.original_filename}</option>)}
          </select>
        </div>
        <div>
          <label className="block text-slate-300 mb-1.5 font-medium">Compare With (Optional)</label>
          <select value={idB} onChange={(e) => setIdB(e.target.value)} className="w-full bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2.5 text-white">
            <option value="">-- Single Image pHash Only --</option>
            {images.map((i) => <option key={i.id} value={i.id}>{i.evidence_id} — {i.original_filename}</option>)}
          </select>
        </div>
        <button onClick={runPHash} disabled={running || !idA} className="px-5 py-2.5 bg-blue-600 hover:bg-blue-500 disabled:opacity-50 text-white font-semibold rounded-lg inline-flex items-center justify-center gap-2">
          <Hash className="h-4 w-4" /> {running ? "Computing..." : "Compute / Compare pHash"}
        </button>
      </div>

      {result && (
        <div className="bg-[#0D1322] border border-slate-800 rounded-xl p-6 space-y-3 text-xs">
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div className="bg-[#070B14] border border-slate-800 p-4 rounded-lg">
              <div className="text-slate-400">Primary pHash</div>
              <div className="font-mono text-cyan-300 mt-1">{result.phash_value}</div>
            </div>
            <div className="bg-[#070B14] border border-slate-800 p-4 rounded-lg">
              <div className="text-slate-400">Similarity</div>
              <div className="text-xl font-bold text-white mt-1">
                {result.similarity_percentage !== null ? `${result.similarity_percentage}%` : "Single Hash"}
              </div>
            </div>
            <div className="bg-[#070B14] border border-slate-800 p-4 rounded-lg">
              <div className="text-slate-400">Hamming Distance</div>
              <div className="text-xl font-bold text-white mt-1">
                {result.hamming_distance !== null ? result.hamming_distance : "N/A"}
              </div>
            </div>
          </div>
          <p className="text-slate-300">{result.observations}</p>
        </div>
      )}

      <div className="bg-[#0D1322] border border-slate-800 rounded-xl p-5 text-xs">
        <h3 className="text-sm font-semibold text-white mb-3">pHash History</h3>
        <div className="space-y-2">
          {history.map((h) => (
            <div key={h.id} className="p-3 rounded-lg bg-[#070B14] border border-slate-800 flex justify-between items-center">
              <div>
                <span className="font-mono text-cyan-400">{h.phash_value}</span>
                {h.compared_phash_value && <span className="text-slate-400"> vs <span className="font-mono text-blue-300">{h.compared_phash_value}</span></span>}
                <div className="text-slate-400 mt-0.5">{h.observations}</div>
              </div>
              {h.similarity_percentage !== null && <span className="font-bold text-emerald-300">{h.similarity_percentage}%</span>}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
